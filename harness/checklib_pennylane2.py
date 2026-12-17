"""Helpers for PennyLane 2 task checks: usage counters and a small independent NumPy simulator."""
import catalyst
import numpy as np
import pennylane2 as qp


class CheckFailed(Exception):
    pass


def expect(condition, message):
    if not condition:
        raise CheckFailed(message)


USED = {"device": 0, "measure": 0, "qjit": 0, "postselect": 0}


def _count(module, name):
    original = getattr(module, name)

    def wrapper(*args, **kwargs):
        # One expression with no assignment: autograph rewrites this function when it is called inside qjit.
        USED.update({name: USED[name] + 1,
                     "postselect": USED["postselect"] + int(kwargs.get("postselect") is not None)})
        return original(*args, **kwargs)

    setattr(module, name, wrapper)


for _name in ("device", "measure", "qjit"):
    _count(qp, _name)
_count(catalyst, "qjit")


def expect_close(got, want, message, tol=1e-5):
    try:
        got = np.array([float(x) for x in np.ravel(np.asarray(got))])
    except (TypeError, ValueError) as e:
        raise CheckFailed(f"{message}: result is not numeric") from e
    want = np.ravel(np.asarray(want, dtype=float))
    expect(got.shape == want.shape, f"{message}: expected {want.size} numbers, got {got.size}")
    expect(np.allclose(got, want, atol=tol), f"{message}: got {got.round(4)}, expected {want.round(4)}")


X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1]).astype(complex)


def rotation(pauli, angle):
    return np.cos(angle / 2) * np.eye(2) - 1j * np.sin(angle / 2) * pauli


class Simulator:
    """State vector with wire 0 as the most significant bit."""

    def __init__(self, n):
        self.n = n
        self.state = np.zeros((2,) * n, dtype=complex)
        self.state[(0,) * n] = 1

    def gate(self, matrix, wire):
        self.state = np.moveaxis(np.tensordot(matrix, self.state, axes=(1, wire)), 0, wire)

    def cnot(self, control, target):
        index = [slice(None)] * self.n
        index[control] = 1
        axis = target - (target > control)
        self.state[tuple(index)] = np.flip(self.state[tuple(index)], axis=axis).copy()

    def probs(self):
        return np.abs(self.state.ravel()) ** 2

    def expval(self, pauli, wire):
        after = np.moveaxis(np.tensordot(pauli, self.state, axes=(1, wire)), 0, wire)
        return float(np.real(np.vdot(self.state, after)))
