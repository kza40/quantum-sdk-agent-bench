"""Grades one answer in a bubblewrap sandbox (Linux or WSL only)."""
import json
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .suites import ROOT, SUITE, TASKS


def task_ids():
    return sorted(p.name for p in TASKS.iterdir() if (p / "check.py").exists())


def task_meta(task):
    return json.loads((TASKS / task / "task.json").read_text(encoding="utf8"))


def entry_point(task):
    return re.search(r'^ENTRY = "(\w+)"', (TASKS / task / "check.py").read_text(encoding="utf8"), re.M)[1]


def grade(task, code, seed=0):
    """Returns works (correct result) and passed (correct, and current API where the task needs it)."""
    nonce = secrets.token_hex(16)
    with tempfile.TemporaryDirectory(prefix="bench-") as tmp:
        work = Path(tmp)
        shutil.copy(TASKS / task / "check.py", work)
        shutil.copy(ROOT / "harness" / SUITE["checklib"], work / "checklib.py")
        (work / "suite.json").write_text(json.dumps(SUITE), encoding="utf8")
        shutil.copy(ROOT / "harness" / "driver.py", work)
        (work / "candidate.py").write_text(code, encoding="utf8", errors="replace")
        # The repo is not mounted, so reference solutions are unreachable.
        # Only the parts of the venv that are needed are mounted, read-only. The rest of its folder is throwaway
        # space, because some Ocean tools cache files there.
        venv = Path(sys.prefix)
        mounts = [x for name in ("bin", "lib", "lib64", "pyvenv.cfg") if (venv / name).exists()
                  for x in ("--ro-bind", str(venv / name), str(venv / name))]
        command = [
            "bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv",
            "--setenv", "HOME", "/tmp", "--setenv", "PATH", "/usr/bin",
            "--setenv", "OMP_NUM_THREADS", "1", "--setenv", "OPENBLAS_NUM_THREADS", "1",
            "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--symlink", "usr/bin", "/bin", "--proc", "/proc", "--dev", "/dev",
            # /tmp comes before the venv, which may itself be under /tmp.
            "--tmpfs", "/tmp", *mounts, "--bind", tmp, "/work", "--chdir", "/work",
            sys.executable, "/work/driver.py",
        ]
        try:
            proc = subprocess.run(command, input=f"{nonce} {seed}\n", capture_output=True, text=True,
                                  errors="replace", timeout=SUITE["wall_seconds"])
        except subprocess.TimeoutExpired:
            return finish(task, {"passed": False, "error_type": "timeout", "detail": "wall clock", "deprecated": []})
        try:
            result = json.loads((work / "result.json").read_text(encoding="utf8"))
            valid = result.pop("nonce") == nonce
        except (OSError, ValueError, KeyError):
            valid = False
        if not valid and not (work / "started").exists():
            raise RuntimeError(f"the sandbox failed before running the answer: {proc.stderr[-500:]}")
        if not valid:
            result = {"passed": False, "error_type": "runtime_error", "deprecated": [],
                      "detail": f"no valid result (exit {proc.returncode}): {proc.stderr[-500:]}"}
        return finish(task, result)


def finish(task, r):
    works = r["passed"]
    clean = works and not r["deprecated"]
    passed = clean if task_meta(task).get("requires_current_api") else works
    if works and not passed:
        r["error_type"] = "deprecated_api"
        r["detail"] = "; ".join(r["deprecated"])
    return {"works": works, "clean": clean, "passed": passed, "error_type": r["error_type"],
            "detail": r["detail"], "deprecated": r["deprecated"]}
