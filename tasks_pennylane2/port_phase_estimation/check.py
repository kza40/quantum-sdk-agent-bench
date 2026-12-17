import numpy as np
from checklib import USED, expect, expect_close

ENTRY = "phase_probs"


def check(fn, rng):
    for n in (2, 3):
        phase = rng.uniform(0.05, 0.95)
        size = 2**n
        k = np.arange(size)
        want = [abs(np.exp(2j * np.pi * k * (phase - m / size)).sum() / size) ** 2 for m in range(size)]
        expect_close(fn(phase, n), want, f"probabilities for phase={phase:.3f}, n={n}")
    expect(USED["device"], "no PennyLane device was used")
