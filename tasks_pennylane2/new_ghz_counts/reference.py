import pennylane2 as qp


def ghz_counts(n, shots):
    @qp.qjit
    @qp.qnode(qp.device("lightning.qubit", wires=n), shots=shots)
    def circuit():
        qp.H(0)
        for i in range(n - 1):
            qp.CNOT(wires=[i, i + 1])
        return qp.sample()

    counts = {}
    for row in circuit():
        key = "".join(str(int(b)) for b in row)
        counts[key] = counts.get(key, 0) + 1
    return counts
