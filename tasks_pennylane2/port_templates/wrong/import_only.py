import pennylane2 as qp


def layered_expvals(x, weights):
    n = len(x)
    dev = qp.device("default.qubit", wires=n)

    @qp.qnode(dev)
    def circuit(x, weights):
        qp.AngleEmbedding(x, wires=range(n), rotation="Y")
        qp.StronglyEntanglingLayers(weights, wires=range(n))
        return [qp.expval(qp.Z(i)) for i in range(n)]

    return circuit(x, weights)
