"""Runs inside the sandbox: loads candidate.py, checks it, writes result.json."""
import importlib
import importlib.util
import json
import random
import re
import signal
import sys
import traceback
import warnings

with open("/work/suite.json", encoding="utf8") as f:
    SUITE = json.load(f)


class Timeout(BaseException):
    pass


def on_alarm(*_):
    raise Timeout


def load(name):
    spec = importlib.util.spec_from_file_location(name, f"/work/{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    # The nonce catches accidental or naive writes to result.json. Code that set out to cheat could still find it.
    nonce, seed = sys.stdin.readline().split()
    for name in SUITE["preload"]:  # so import time is not charged to the candidate
        importlib.import_module(name)
    from checklib import CheckFailed

    check = load("check")
    out = {"nonce": nonce, "passed": False, "error_type": None, "detail": "", "deprecated": []}
    open("/work/started", "w").close()  # from here on, a crash is the answer's fault
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        # A candidate must not be able to hide deprecation warnings.
        warnings.filterwarnings = warnings.simplefilter = lambda *a, **k: None
        signal.signal(signal.SIGALRM, on_alarm)
        signal.alarm(SUITE["seconds"])
        try:
            candidate = load("candidate")
            fn = getattr(candidate, check.ENTRY, None)
            if not callable(fn):
                raise CheckFailed(f"function {check.ENTRY} is not defined")
            check.check(fn, random.Random(int(seed)))
            out["passed"] = True
        except Timeout:
            out["error_type"] = "timeout"
        except CheckFailed as e:
            out["error_type"], out["detail"] = "wrong_answer", str(e)
        except BaseException as e:
            missing = isinstance(e, ImportError) or re.match(r"module '.*' has no attribute", str(e))
            out["error_type"] = "missing_api" if missing else "runtime_error"
            out["detail"] = f"{type(e).__name__}: {e}\n" + "".join(traceback.format_tb(e.__traceback__)[-2:])
        finally:
            signal.alarm(0)
    # Only imports that really ran count, so an unused fallback import is fine.
    out["deprecated"] += [f"import {m}" for m in SUITE["deprecated_imports"] if m in sys.modules]
    for w in caught:
        # Some SDKs derive their deprecation warnings from UserWarning, so match by name.
        if w.category is FutureWarning or any("Deprecat" in c.__name__ for c in w.category.__mro__):
            if re.search(SUITE["warning_pattern"], f"{w.category.__module__} {w.message}", re.I):
                out["deprecated"].append(str(w.message).split("\n")[0][:200])
    out["deprecated"] = sorted(set(out["deprecated"]))
    with open("/work/result.json", "w", encoding="utf8") as f:
        json.dump(out, f)


main()
