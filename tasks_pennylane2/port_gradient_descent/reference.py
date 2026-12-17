import jax.numpy as jnp
import pennylane2 as qp


@qp.qnode(qp.device("lightning.qubit", wires=2))
def cost(angles):
    qp.RX(angles[0], wires=0)
    qp.RY(angles[1], wires=1)
    qp.CNOT(wires=[0, 1])
    return qp.expval(qp.Z(1))


@qp.qjit
def step(angles, stepsize):
    return angles - stepsize * qp.grad(cost)(angles)


def train(angles, steps, stepsize):
    angles = jnp.array(angles, dtype=float)
    for _ in range(steps):
        angles = step(angles, stepsize)
    return angles, cost(angles)
