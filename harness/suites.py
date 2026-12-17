"""One entry per SDK. Choose with the SUITE environment variable (default: ocean)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REPLY = (
    "Reply with one Python code block containing a complete module: all imports and the requested function. "
    "The code runs without network access"
)

SUITES = {
    "ocean": {
        "tasks": "tasks_ocean",
        "checklib": "checklib_ocean.py",
        "preload": ["dimod", "dwave.graphs", "dwave.optimization", "dwave.samplers", "dwave.system"],
        "warning_pattern": "dwave|dimod|penaltymodel|minorminer",
        "deprecated_imports": ["dwave_networkx", "penaltymodel", "dwavebinarycsp", "neal", "greedy", "tabu",
                               "dwave_neal"],
        "seconds": 30,
        "wall_seconds": 60,
        "system": f"You write Python for the D-Wave Ocean SDK, version 9.6.0, on Python 3.12. {REPLY} or a QPU.",
        "guide": None,
        "results": "ocean.jsonl",
    },
    "pennylane2": {
        "tasks": "tasks_pennylane2",
        "checklib": "checklib_pennylane2.py",
        "preload": ["jax", "pennylane2"],
        "warning_pattern": "pennylane|catalyst",
        "deprecated_imports": ["pennylane"],
        "seconds": 120,  # qjit compiles every circuit
        "wall_seconds": 180,
        "system": (
            "You write Python for PennyLane 2, version 2.0.0b1 (the open beta, imported as `pennylane2`), "
            "on Python 3.12. JAX 0.7.1, NumPy and SciPy are installed. PennyLane Classic (`pennylane`) and "
            f"Optax are not. {REPLY}."
        ),
        # Xanadu's own "Coming from PennyLane Classic" page, unedited, from the v2.0.0b1 tag (Apache-2.0).
        "guide": "guides/pennylane2-official-guide.rst",
        "results": "pennylane2.jsonl",
    },
}
NAME = os.environ.get("SUITE", "ocean")
if NAME not in SUITES:
    raise SystemExit(f"SUITE must be one of {sorted(SUITES)}")
SUITE = SUITES[NAME]
TASKS = ROOT / SUITE["tasks"]
