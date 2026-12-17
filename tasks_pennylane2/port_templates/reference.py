import pennylane2 as qp


def layered_expvals(x, weights):
    n = len(x)

    @qp.qjit
    @qp.qnode(qp.device("lightning.qubit", wires=n))
    def circuit(x, weights):
        for i in range(n):
            qp.RY(x[i], wires=i)
        for layer in range(weights.shape[0]):
            for i in range(n):
                qp.Rot(weights[layer, i, 0], weights[layer, i, 1], weights[layer, i, 2], wires=i)
            offset = layer % (n - 1) + 1
            for i in range(n):
                qp.CNOT(wires=[i, (i + offset) % n])
        return [qp.expval(qp.Z(i)) for i in range(n)]

    return circuit(x, weights)
