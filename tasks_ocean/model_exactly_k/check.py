import dimod
from checklib import binary_assignments, expect, expect_bqm, ground_states

ENTRY = "exactly_k_bqm"


def check(fn, rng):
    for n in (1, 4, 6, 9):
        variables = [f"v{i}" for i in rng.sample(range(100), n)]
        for k in {0, n, rng.randint(0, n)}:
            bqm = fn(list(variables), k)
            expect_bqm(bqm)
            expect(bqm.vartype is dimod.BINARY, "BQM is not binary-valued")
            expect(set(bqm.variables) == set(variables), "BQM variables differ from the input labels")
            want = {a for a in binary_assignments(n) if sum(a) == k}
            expect(ground_states(bqm, variables) == want, f"wrong ground states for n={n}, k={k}")
