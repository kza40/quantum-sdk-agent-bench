import dimod
from checklib import binary_assignments, expect, expect_bqm, ground_states

ENTRY = "best_at_most_k_bqm"


def check(fn, rng):
    for n, top in ((3, 5), (5, 3), (6, 200), (6, 1000)):
        values = {f"item{i}": rng.randint(1, top) for i in range(n)}
        for k in {1, rng.randint(1, n - 1), n - 1}:
            bqm = fn(dict(values), k)
            expect_bqm(bqm, max_variables=n + 8)
            expect(bqm.vartype is dimod.BINARY, "BQM is not binary-valued")
            weights = list(values.values())
            allowed = [a for a in binary_assignments(n) if sum(a) <= k]
            totals = {a: sum(x * w for x, w in zip(a, weights)) for a in allowed}
            best = max(totals.values())
            want = {a for a, total in totals.items() if total == best}
            expect(ground_states(bqm, values) == want, f"wrong ground states for values={values}, k={k}")
