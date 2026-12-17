import jax
import jax.numpy as jnp
import pennylane2 as qp


@qp.qnode(qp.device("lightning.qubit", wires=2))
def cost(angles):
    qp.RX(angles[0], wires=0)
    qp.RY(angles[1], wires=1)
    qp.CNOT(wires=[0, 1])
    return qp.expval(qp.Z(1))


def train(angles, steps, stepsize):
    angles = jnp.array(angles)
    for _ in range(steps):
        angles = angles - stepsize * jax.grad(cost)(angles)
    return angles, cost(angles)
