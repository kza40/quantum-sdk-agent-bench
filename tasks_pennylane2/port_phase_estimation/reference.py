import numpy as np
import pennylane2 as qp


def phase_probs(phase, n):
    U = np.diag([1, np.exp(2j * np.pi * phase)])
    estimation = list(range(n))
    target = n

    @qp.qjit
    @qp.qnode(qp.device("lightning.qubit", wires=n + 1))
    def circuit():
        qp.X(target)
        qp.QuantumPhaseEstimation(qp.QubitUnitary(U, wires=[target]), estimation_wires=estimation)
        return qp.probs(wires=estimation)

    return circuit()
