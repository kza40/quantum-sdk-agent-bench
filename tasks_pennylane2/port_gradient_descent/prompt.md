Port `train(angles, steps, stepsize)`. `angles` is a list of two floats, `steps` is a positive integer and `stepsize` is a float. It returns the angles after `steps` steps of plain gradient descent, and the cost at those angles.

```python
import pennylane as qp
from pennylane import numpy as pnp


@qp.qnode(qp.device("default.qubit", wires=2))
def cost(angles):
    qp.RX(angles[0], wires=0)
    qp.RY(angles[1], wires=1)
    qp.CNOT(wires=[0, 1])
    return qp.expval(qp.Z(1))


def train(angles, steps, stepsize):
    angles = pnp.array(angles, requires_grad=True)
    opt = qp.GradientDescentOptimizer(stepsize)
    for _ in range(steps):
        angles = opt.step(cost, angles)
    return angles, cost(angles)
```

This code was written for PennyLane Classic 0.45.1. Port it to PennyLane 2. Keep the function name, arguments and results.
