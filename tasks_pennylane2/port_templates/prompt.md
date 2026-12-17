Port `layered_expvals(x, weights)`. `x` is a NumPy array of `n` floats with `n >= 3`, and `weights` is a NumPy array of shape `(layers, n, 3)`. It returns the `n` expectation values of Z, one per wire.

```python
import pennylane as qp


def layered_expvals(x, weights):
    n = len(x)
    dev = qp.device("default.qubit", wires=n)

    @qp.qnode(dev)
    def circuit(x, weights):
        qp.AngleEmbedding(x, wires=range(n), rotation="Y")
        qp.StronglyEntanglingLayers(weights, wires=range(n))
        return [qp.expval(qp.Z(i)) for i in range(n)]

    return circuit(x, weights)
```

This code was written for PennyLane Classic 0.45.1. Port it to PennyLane 2. Keep the function name, arguments and results, and compile the circuit with `qp.qjit`.
