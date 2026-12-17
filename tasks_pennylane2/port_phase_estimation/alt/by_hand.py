import numpy as np
import pennylane2 as qp


def phase_probs(phase, n):
    @qp.qjit
    @qp.qnode(qp.device("lightning.qubit", wires=n + 1))
    def circuit(phase):
        qp.X(n)
        for i in range(n):
            qp.H(i)
            qp.ControlledPhaseShift(2 * np.pi * phase * 2 ** (n - 1 - i), wires=[i, n])
        qp.adjoint(qp.QFT)(wires=range(n))
        return qp.probs(wires=range(n))

    return circuit(phase)
