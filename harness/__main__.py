"""python -m harness run --cap 6   |   python -m harness regrade   |   python -m harness score"""
import argparse
import hashlib
import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

from .extract import extract_code
from .models import MODELS, ask, client, system_prompt
from .runner import entry_point, grade, task_ids, task_meta
from .suites import ROOT, SUITE, TASKS

RESULTS = ROOT / "results"


def read(path):
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf8").splitlines() if path.exists() else [], 1):
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            print(f"WARNING: skipped damaged line {number} of {path.name}")
    return rows


def task_prompt(task):
    return (TASKS / task / "prompt.md").read_text(encoding="utf8")


def prompt_hash(task, condition):
    return hashlib.sha256((system_prompt(condition) + "\0" + task_prompt(task)).encode()).hexdigest()[:12]


def current(rows):
    """Rows whose question has not changed since they were answered. Rows from before hashing count as current."""
    tasks = set(task_ids())
    return [r for r in rows if r["task"] in tasks
            and r.get("prompt_hash") in (None, prompt_hash(r["task"], r["condition"]))]


def judge(task, sample, reply):
    """Grades a reply. Every model faces the same hidden instances for a given sample number."""
    code = extract_code(reply["text"], entry_point(task))
    try:
        result = grade(task, code, seed=1000 + sample)
    except Exception as e:  # our fault, not the model's: keep the paid reply so it can be regraded
        result = {"works": False, "clean": False, "passed": False, "error_type": "harness_error",
                  "detail": f"{type(e).__name__}: {e}", "deprecated": []}
    if not result["passed"] and result["error_type"] != "harness_error":
        if reply["finish"] == "refusal":
            result["error_type"] = "refusal"
        elif reply["finish"] == "max_tokens":
            result["error_type"] = "cut_off"
    return {**result, "code": code}


def one_run(model, condition, task, sample):
    reply = ask(model, condition, task_prompt(task))
    return {"model": model, "condition": condition, "task": task, "category": task_meta(task)["category"],
            "sample": sample, "prompt_hash": prompt_hash(task, condition), **reply, **judge(task, sample, reply)}


def run(args):
    path = RESULTS / args.out
    models = list(MODELS) if args.models == "all" else args.models.split(",")
    unknown = set(models) - set(MODELS)
    if unknown:
        raise SystemExit(f"unknown models: {sorted(unknown)}")
    if args.condition == "guide" and not SUITE["guide"]:
        raise SystemExit("there is no guide for this SDK")
    client()  # stop here if the key is missing
    done = {(r["model"], r["condition"], r["task"], r["sample"]) for r in current(read(path))}
    # The cap covers everything recorded in results/, for both SDKs.
    spent = sum(r["cost_usd"] for p in RESULTS.glob("*.jsonl") for r in read(p))
    jobs = [(m, args.condition, t, s) for s in range(args.samples) for t in task_ids() for m in models
            if (m, args.condition, t, s) not in done]
    print(f"{len(jobs)} runs to do, {len(done)} already done, ${spent:.2f} of ${args.cap:.2f} spent")
    if path.exists() and path.stat().st_size and not path.read_bytes().endswith(b"\n"):
        with path.open("a", encoding="utf8", newline="\n") as f:
            f.write("\n")
    with ThreadPoolExecutor(args.workers) as pool, path.open("a", encoding="utf8", newline="\n") as f:
        while jobs and spent < args.cap:  # small batches, so the cap can overshoot by one batch at most
            batch, jobs = jobs[:args.workers], jobs[args.workers:]
            for future in as_completed([pool.submit(one_run, *job) for job in batch]):
                try:
                    row = future.result()
                except Exception as e:  # one failed request must not lose the rest of a paid batch
                    print(f"NOT RECORDED {type(e).__name__}: {e}")
                    continue
                spent += row["cost_usd"]
                f.write(json.dumps(row) + "\n")
                f.flush()
                status = "pass" if row["passed"] else row["error_type"]
                print(f"{row['model']:18} {row['task']:26} {status:14} ${spent:.2f}")
    if jobs:
        print(f"STOPPED at the ${args.cap:.2f} cap with {len(jobs)} runs left")


def regrade(args):
    """Grades the saved replies again. Free: no model is called."""
    path = RESULTS / args.out
    rows = read(path)
    valid = {id(r) for r in current(rows)}

    def again(r):
        return {**r, **judge(r["task"], r["sample"], r)} if id(r) in valid else r

    with ThreadPoolExecutor(args.workers) as pool:
        new = list(pool.map(again, rows))
    for a, b in zip(rows, new):
        if (a["passed"], a["error_type"]) != (b["passed"], b["error_type"]):
            print(f"CHANGED {a['model']} {a['task']} #{a['sample']}: {a['error_type']} -> {b['error_type']} {b['detail'][:200]}")
    temporary = path.with_suffix(".tmp")
    temporary.write_text("".join(json.dumps(r) + "\n" for r in new), encoding="utf8", newline="\n")
    temporary.replace(path)
    print(f"regraded {len(valid)} of {len(rows)} rows")


def task_average(rows):
    """Expected number of tasks passed in one attempt: the sum of each task's own pass rate."""
    by_task = defaultdict(list)
    for r in rows:
        by_task[r["task"]].append(r["passed"])
    return sum(sum(v) / len(v) for v in by_task.values())


def score(args):
    rows = current(read(RESULTS / args.out))
    if not rows:
        raise SystemExit("no results yet")
    categories = sorted({r["category"] for r in rows})
    print("| model | condition | avg tasks passed | passed | works | works, current API | " + " | ".join(categories) + " | cost |")
    print("|" + "---|" * (len(categories) + 7))
    groups, warnings = defaultdict(list), []
    for r in rows:
        groups[r["model"], r["condition"]].append(r)
    for (model, condition), rs in sorted(groups.items(), key=lambda g: -task_average(g[1])):
        def cell(field, subset=rs):
            return f"{sum(r[field] for r in subset)}/{len(subset)}"
        expected = len(task_ids()) * (max(r["sample"] for r in rs) + 1)
        graded = [r for r in rs if r["error_type"] != "harness_error"]
        average = f"{task_average(rs):.1f} of {len(task_ids())}"
        if len(graded) != expected:
            average = "INCOMPLETE"
            warnings.append(f"{model} {condition}: {len(graded)} of {expected} answers graded. Do not use this row yet.")
        by_category = [cell("passed", [r for r in rs if r["category"] == c]) for c in categories]
        print(f"| {model} | {condition} | {average} | {cell('passed')} | {cell('works')} | {cell('clean')} | " + " | ".join(by_category)
              + f" | ${sum(r['cost_usd'] for r in rs):.2f} |")
    for w in warnings:
        print(f"WARNING: {w}")
    print("\nFailures (error labels are automatic; read the answer before quoting one):")
    for r in sorted(rows, key=lambda r: (r["task"], r["model"], r["condition"], r["sample"])):
        if not r["passed"]:
            detail = r["detail"].splitlines()[0][:160] if r["detail"] else ""
            print(f"- {r['task']} / {r['model']} {r['condition']} #{r['sample']}: {r['error_type']}: {detail}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="harness")
    sub = p.add_subparsers(required=True)
    a = sub.add_parser("run")
    a.add_argument("--models", default="all", help="all, or a comma-separated list")
    a.add_argument("--condition", choices=["bare", "guide"], default="bare",
                   help="guide puts the SDK's own documentation in the prompt")
    a.add_argument("--samples", type=int, default=1)
    a.add_argument("--cap", type=float, required=True, help="stop once results/ adds up to this many US dollars")
    a.set_defaults(fn=run)
    sub.add_parser("regrade").set_defaults(fn=regrade)
    sub.add_parser("score").set_defaults(fn=score)
    for a in sub.choices.values():
        a.add_argument("--out", default=SUITE["results"])
        a.add_argument("--workers", type=int, default=3, help="more than 4 risks false timeouts")
    args = p.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
