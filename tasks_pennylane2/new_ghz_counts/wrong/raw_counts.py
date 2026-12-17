import pennylane2 as qp


def ghz_counts(n, shots):
    @qp.qjit
    @qp.qnode(qp.device("lightning.qubit", wires=n), shots=shots)
    def circuit():
        qp.H(0)
        for i in range(n - 1):
            qp.CNOT(wires=[i, i + 1])
        return qp.counts()

    return circuit()
