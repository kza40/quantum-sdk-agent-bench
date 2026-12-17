import pennylane2 as qp


def ising_probs(J, h, time, steps):
    H = qp.dot([J, J, h, h, h], [qp.Z(0) @ qp.Z(1), qp.Z(1) @ qp.Z(2), qp.X(0), qp.X(1), qp.X(2)])

    @qp.qjit
    @qp.qnode(qp.device("lightning.qubit", wires=3))
    def circuit():
        qp.TrotterProduct(H, time=time, n=steps)
        return qp.probs(wires=[0, 1, 2])

    return circuit()
