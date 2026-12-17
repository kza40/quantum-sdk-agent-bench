import numpy as np
from checklib import USED, Simulator, X, expect, expect_close, rotation

ENTRY = "ising_probs"


def check(fn, rng):
    bits = np.array(list(np.ndindex(2, 2, 2)))
    z = 1 - 2 * bits
    energy = (z[:, 0] * z[:, 1] + z[:, 1] * z[:, 2]).reshape(2, 2, 2)
    for steps in (1, 3, 8):
        J, h, time = rng.uniform(0.3, 1.5), rng.uniform(0.3, 1.5), rng.uniform(0.4, 2.0)
        dt = time / steps
        sim = Simulator(3)
        for _ in range(steps):
            sim.state = sim.state * np.exp(-1j * dt * J * energy)
            for i in range(3):
                sim.gate(rotation(X, 2 * h * dt), i)
        expect_close(fn(J, h, time, steps), sim.probs(), f"probabilities for steps={steps}")
    expect(USED["device"], "no PennyLane device was used")
