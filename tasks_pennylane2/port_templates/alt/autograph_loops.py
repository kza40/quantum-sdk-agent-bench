import pennylane2 as qp


def layered_expvals(x, weights):
    n = len(x)
    layers = weights.shape[0]

    @qp.qjit(autograph=True)
    @qp.qnode(qp.device("lightning.qubit", wires=n))
    def circuit(x, weights):
        for i in range(n):
            qp.RY(x[i], wires=i)
        for l in range(layers):
            for i in range(n):
                qp.RZ(weights[l, i, 0], wires=i)
                qp.RY(weights[l, i, 1], wires=i)
                qp.RZ(weights[l, i, 2], wires=i)
            for i in range(n):
                qp.CNOT(wires=[i, (i + l % (n - 1) + 1) % n])
        return [qp.expval(qp.Z(i)) for i in range(n)]

    return circuit(x, weights)
