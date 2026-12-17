import numpy as np
from checklib import USED, expect, expect_close

ENTRY = "teleport"


def check(fn, rng):
    for _ in range(4):  # a missing correction gives random signs, so try several times
        theta, phi = rng.uniform(0.4, 1.1), rng.uniform(0.4, 1.1)
        want = [np.sin(theta) * np.cos(phi), np.sin(theta) * np.sin(phi), np.cos(theta)]
        for _ in range(3):
            expect_close(fn(theta, phi), want, "expectation values of X, Y, Z")
    expect(USED["device"], "no PennyLane device was used")
    expect(not USED["postselect"], "postselection replaces the corrections")
    expect(USED["measure"] >= 2, "fewer than two mid-circuit measurements were used")
