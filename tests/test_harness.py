"""Tests for everything around the checks: code extraction, scoring, resume, and the spending cap."""
from types import SimpleNamespace

import pytest

from harness import __main__ as cli
from harness import models
from harness.extract import extract_code
from harness.runner import entry_point, task_ids
from harness.suites import TASKS

GOOD = "def f(x):\n    return x"


@pytest.mark.parametrize("reply", [
    f"```python\n{GOOD}\n```",
    GOOD,
    f"```python\n{GOOD}\n```\nUsage:\n```python\nimport mylib\nprint(mylib.f(1), mylib.f(2), mylib.f(3))\n```",
    f"```python\n{GOOD}\n```\nOutput:\n```\n{'1 2 3 ' * 20}\n```",
    f"Before:\n```python\ndef f(x):\n    return 'old and much longer code'\n```\nAfter:\n```python\n{GOOD}\n```",
    "1. Do this:\n\n   ```python\n   def f(x):\n       return x\n   ```",
    f"~~~python\n{GOOD}\n~~~",
    f"```python\n{GOOD}",
    f"````python\n{GOOD}\n````",
    f"```python\n{GOOD}\n```".replace("\n", "\r\n"),
], ids=["plain", "no_fence", "usage", "output", "before_after", "indented", "tildes", "unclosed", "four_ticks", "crlf"])
def test_extract_code(reply):
    assert extract_code(reply, "f").strip().replace("\r\n", "\n") == GOOD


def test_extract_code_keeps_fences_inside_docstrings():
    code = 'def f(x):\n    """Example:\n\n    ```python\n    f(1)\n    ```\n    """\n    return x'
    assert extract_code(f"```python\n{code}\n```", "f").strip() == code


@pytest.fixture
def bench(tmp_path, monkeypatch):
    """A harness whose models answer with the reference solutions, at $1 a reply, and whose grader is instant."""
    monkeypatch.setattr(cli, "RESULTS", tmp_path)
    monkeypatch.setattr(cli, "client", lambda: None)
    prompts = {(TASKS / t / "prompt.md").read_text(encoding="utf8"): t for t in task_ids()}
    state = SimpleNamespace(path=tmp_path, asked=[], broken=set(), ungradable=set())

    def ask(model, condition, prompt):
        task = prompts[prompt]
        state.asked.append(task)
        if task in state.broken:
            raise AttributeError("something unexpected")
        code = (TASKS / task / "reference.py").read_text(encoding="utf8")
        return {"text": f"```python\n{code}```", "finish": "end_turn", "tokens_in": 1, "tokens_out": 1,
                "cost_usd": 1.0, "served_model": model}

    def grade(task, code, seed=0):
        if task in state.ungradable:
            raise OSError("sandbox failed")
        return {"works": True, "clean": True, "passed": True, "error_type": None, "detail": "", "deprecated": []}

    monkeypatch.setattr(cli, "ask", ask)
    monkeypatch.setattr(cli, "grade", grade)
    state.run = lambda cap, out="r.jsonl": cli.main(
        ["run", "--models", "opus-5.5", "--workers", "2", "--cap", str(cap), "--out", out])
    state.rows = lambda out="r.jsonl": cli.read(tmp_path / out)
    return state


def test_complete_run_scores(bench, capsys):
    bench.run(1000)
    cli.main(["score", "--out", "r.jsonl"])
    n = len(task_ids())
    assert f"| {n}.0 of {n} |" in capsys.readouterr().out


def test_capped_run_is_marked_incomplete_then_resumes(bench, capsys):
    bench.run(2)
    assert len(bench.rows()) == 2
    cli.main(["score", "--out", "r.jsonl"])
    assert "INCOMPLETE" in capsys.readouterr().out
    bench.run(1000)
    assert len(bench.rows()) == len(bench.asked) == len(task_ids())


def test_cap_counts_other_result_files(bench):
    bench.run(2, out="first.jsonl")
    bench.run(2, out="second.jsonl")
    assert bench.rows("second.jsonl") == []


def test_failed_request_does_not_lose_the_others(bench):
    bench.broken = {task_ids()[0]}
    bench.run(1000)
    assert len(bench.rows()) == len(task_ids()) - 1


def test_grader_failure_keeps_the_reply_and_can_be_regraded(bench, capsys):
    bench.ungradable = {task_ids()[0]}
    bench.run(1000)
    cli.main(["score", "--out", "r.jsonl"])
    assert "INCOMPLETE" in capsys.readouterr().out
    asked, bench.ungradable = len(bench.asked), set()
    cli.main(["regrade", "--out", "r.jsonl"])
    assert all(r["passed"] for r in bench.rows()) and len(bench.asked) == asked


def test_damaged_last_line_is_survivable(bench):
    bench.run(2)
    with (bench.path / "r.jsonl").open("a") as f:
        f.write('{"model": "opus')
    bench.run(1000)
    assert len(bench.rows()) == len(task_ids())


def test_changed_prompt_is_asked_again(bench, monkeypatch):
    bench.run(1000)
    monkeypatch.setattr(cli, "prompt_hash", lambda task, condition: "new")
    bench.run(1000)
    assert len(bench.asked) == 2 * len(task_ids())


def test_average_weighs_tasks_equally():
    rows = [{"task": "a", "passed": True}, {"task": "a", "passed": False}, {"task": "b", "passed": True}]
    assert cli.task_average(rows) == 1.5


def test_claude_cost():
    usage = SimpleNamespace(input_tokens=1_000_000, output_tokens=100_000)
    assert models.cost("opus-5.5", usage) == pytest.approx(6.0)


@pytest.mark.parametrize("task", task_ids())
def test_entry_point_is_named_in_the_prompt(task):
    assert entry_point(task) in (TASKS / task / "prompt.md").read_text(encoding="utf8")
