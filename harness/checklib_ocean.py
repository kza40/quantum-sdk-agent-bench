"""Helpers for task checks. Copied into the sandbox next to check.py."""
import itertools

import dimod
from dwave.system.testing import MockDWaveSampler


class CheckFailed(Exception):
    pass


def expect(condition, message):
    if not condition:
        raise CheckFailed(message)


def expect_bqm(bqm, max_variables=20):
    expect(isinstance(bqm, dimod.BinaryQuadraticModel), f"expected a BQM, got {type(bqm).__name__}")
    expect(bqm.num_variables <= max_variables, f"BQM has {bqm.num_variables} variables, limit {max_variables}")


def ground_states(bqm, variables, tol=1e-6):
    """Lowest-energy assignments, projected onto `variables` as tuples."""
    variables = list(variables)
    missing = [v for v in variables if v not in bqm.variables]
    expect(not missing, f"model is missing variables {missing}")
    samples = dimod.ExactSolver().sample(bqm)
    energies = samples.record.energy
    columns = [samples.variables.index(v) for v in variables]
    best = samples.record.sample[energies <= energies.min() + tol][:, columns]
    return {tuple(int(x) for x in row) for row in best}


def binary_assignments(n):
    return itertools.product((0, 1), repeat=n)


class CountingSampler(dimod.ExactSolver):
    """Exact solver that records whether the candidate used it."""

    def __init__(self):
        super().__init__()
        self.calls = 0

    def sample(self, *args, **kwargs):
        self.calls += 1
        return super().sample(*args, **kwargs)


class Recorder(MockDWaveSampler):
    """Mock QPU that logs what was submitted to it."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.log = []

    def sample(self, bqm, **kwargs):
        self.log.append((bqm.copy(), kwargs))
        return super().sample(bqm, **kwargs)
