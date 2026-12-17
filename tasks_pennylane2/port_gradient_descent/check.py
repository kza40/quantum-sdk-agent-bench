import numpy as np
from checklib import USED, expect, expect_close

ENTRY = "train"


def check(fn, rng):
    for steps in (1, 4, 12):
        start = [rng.uniform(0.2, 1.2), rng.uniform(0.2, 1.2)]
        size = rng.choice((0.05, 0.1, 0.2))
        out = fn(list(start), steps, size)
        expect(isinstance(out, (tuple, list)) and len(out) == 2, "expected (angles, cost)")
        a, b = start  # the cost is cos(a) cos(b)
        for _ in range(steps):
            a, b = a + size * np.sin(a) * np.cos(b), b + size * np.cos(a) * np.sin(b)
        expect_close(out[0], [a, b], "final angles")
        expect_close(out[1], [np.cos(a) * np.cos(b)], "final cost")
    expect(USED["device"], "no PennyLane device was used")
