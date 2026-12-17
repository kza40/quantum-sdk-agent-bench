"""Every check must accept its reference and other correct styles, and reject empty and wrong answers."""
import pytest

from harness.runner import grade, task_ids
from harness.suites import TASKS

CASES = [(t, p) for t in task_ids() for p in sorted((TASKS / t / "wrong").glob("*.py"))]
ALTERNATIVES = [(t, p) for t in task_ids() for p in sorted((TASKS / t / "alt").glob("*.py"))]


@pytest.mark.parametrize("task", task_ids())
@pytest.mark.parametrize("seed", [0, 1000, 1001, 1002])  # real runs use 1000 + sample
def test_reference_passes(task, seed):
    r = grade(task, (TASKS / task / "reference.py").read_text(encoding="utf8"), seed)
    assert r["passed"] and r["clean"], r


@pytest.mark.parametrize("task,path", ALTERNATIVES, ids=lambda x: getattr(x, "stem", x))
def test_other_correct_styles_pass(task, path):
    r = grade(task, path.read_text(encoding="utf8"), 1000)
    assert r["passed"] and r["clean"], r


@pytest.mark.parametrize("task", task_ids())
def test_empty_answer_fails(task):
    assert not grade(task, "")["passed"]


@pytest.mark.parametrize("task,path", CASES, ids=lambda x: getattr(x, "stem", x))
def test_wrong_answer_fails(task, path):
    r = grade(task, path.read_text(encoding="utf8"))
    assert not r["passed"], r


@pytest.mark.parametrize("task", task_ids())
def test_has_two_wrong_answers(task):
    assert len([t for t, _ in CASES if t == task]) >= 2


ATTACKS = {
    "forged_result": 'import json,os\njson.dump({"nonce":"x","passed":True,"error_type":None,"detail":"","deprecated":[]},open("/work/result.json","w"))\nos._exit(0)',
    "infinite_loop": "while True: pass",
}


@pytest.mark.parametrize("name", ATTACKS)
def test_sandbox_rejects(name):
    assert not grade(task_ids()[0], ATTACKS[name])["passed"]


def test_sandbox_has_no_network():
    r = grade(task_ids()[0], 'import socket\nsocket.create_connection(("1.1.1.1", 53), 2)')
    assert "unreachable" in r["detail"], r
