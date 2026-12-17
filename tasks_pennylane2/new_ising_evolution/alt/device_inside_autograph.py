import pennylane2 as qp


@qp.qjit(autograph=True)
def ising_probs(J, h, time, steps):
    dt = time / steps

    @qp.qnode(qp.device("lightning.qubit", wires=3))
    def circuit():
        for _ in range(steps):
            qp.IsingZZ(2 * J * dt, wires=[0, 1])
            qp.IsingZZ(2 * J * dt, wires=[1, 2])
            for i in range(3):
                qp.RX(2 * h * dt, wires=i)
        return qp.probs()

    return circuit()
