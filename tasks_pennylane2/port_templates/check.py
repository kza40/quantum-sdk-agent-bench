import numpy as np
from checklib import USED, Simulator, Y, Z, expect, expect_close, rotation

ENTRY = "layered_expvals"


def check(fn, rng):
    for n, layers in ((3, 1), (3, 3), (4, 3)):
        x = np.array([rng.uniform(-2, 2) for _ in range(n)])
        weights = np.array([[[rng.uniform(-2, 2) for _ in range(3)] for _ in range(n)] for _ in range(layers)])
        sim = Simulator(n)
        for i in range(n):
            sim.gate(rotation(Y, x[i]), i)
        for layer in range(layers):
            for i in range(n):
                phi, theta, omega = weights[layer, i]
                sim.gate(rotation(Z, omega) @ rotation(Y, theta) @ rotation(Z, phi), i)
            for i in range(n):
                sim.cnot(i, (i + layer % (n - 1) + 1) % n)
        want = [sim.expval(Z, i) for i in range(n)]
        expect_close(fn(x.copy(), weights.copy()), want, f"expectation values for n={n}, layers={layers}")
    expect(USED["device"], "no PennyLane device was used")
    expect(USED["qjit"], "the circuit is not compiled with qjit")
