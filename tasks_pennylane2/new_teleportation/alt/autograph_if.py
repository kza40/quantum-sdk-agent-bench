import pennylane2 as qp


@qp.qjit(autograph=True)
@qp.qnode(qp.device("lightning.qubit", wires=3))
def circuit(theta, phi):
    qp.RY(theta, wires=0)
    qp.RZ(phi, wires=0)
    qp.H(1)
    qp.CNOT(wires=[1, 2])
    qp.CNOT(wires=[0, 1])
    qp.H(0)
    m0 = qp.measure(0)
    m1 = qp.measure(1)
    if m1:
        qp.X(2)
    if m0:
        qp.Z(2)
    return qp.expval(qp.X(2)), qp.expval(qp.Y(2)), qp.expval(qp.Z(2))


def teleport(theta, phi):
    return tuple(float(v) for v in circuit(theta, phi))
