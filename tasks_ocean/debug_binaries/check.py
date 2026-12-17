import dimod
from checklib import binary_assignments, expect

ENTRY = "cheapest_k_cqm"


def check(fn, rng):
    for n in (2, 5, 8):
        costs = [rng.randint(1, 30) for _ in range(n)]
        for k in {1, n, rng.randint(1, n)}:
            cqm = fn(list(costs), k)
            expect(isinstance(cqm, dimod.ConstrainedQuadraticModel), f"expected a CQM, got {type(cqm).__name__}")
            expect(set(cqm.variables) == set(range(n)), "variables are not 0..n-1")
            feasible = {}
            for a in binary_assignments(n):
                sample = dict(enumerate(a))
                expect(cqm.check_feasible(sample) == (sum(a) >= k), f"wrong feasibility for {a}, k={k}")
                if sum(a) >= k:
                    feasible[a] = (cqm.objective.energy(sample), sum(c * x for c, x in zip(costs, a)))
            low = min(e for e, _ in feasible.values())
            best = min(c for _, c in feasible.values())
            got = {a for a, (e, _) in feasible.items() if e <= low + 1e-6}
            want = {a for a, (_, c) in feasible.items() if c == best}
            expect(got == want, "objective minimum is not the cheapest pick")
