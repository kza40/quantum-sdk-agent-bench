import pennylane2 as qp


def ghz_counts(n, shots):
    @qp.qjit
    @qp.set_shots(shots)
    @qp.qnode(qp.device("lightning.qubit", wires=n))
    def circuit():
        qp.H(0)
        for i in range(1, n):
            qp.CNOT(wires=[0, i])
        return qp.counts()

    states, counts = circuit()
    return {format(int(s), f"0{n}b"): int(c) for s, c in zip(states, counts) if int(c)}
