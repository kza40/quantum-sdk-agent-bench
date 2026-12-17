Port `phase_probs(phase, n)`. `phase` is a float in `[0, 1)` and `n` is the number of estimation wires. It returns the `2**n` probabilities of the phase-estimation register.

```python
import numpy as np
import pennylane as qp


def phase_probs(phase, n):
    U = np.diag([1, np.exp(2j * np.pi * phase)])
    estimation = list(range(n))
    target = n
    dev = qp.device("default.qubit", wires=n + 1)

    @qp.qnode(dev)
    def circuit():
        qp.X(target)
        qp.QuantumPhaseEstimation(U, target_wires=[target], estimation_wires=estimation)
        return qp.probs(wires=estimation)

    return circuit()
```

This code was written for PennyLane Classic 0.45.1. Port it to PennyLane 2. Keep the function name, arguments and results.
