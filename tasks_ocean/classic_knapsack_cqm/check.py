import dimod
from checklib import binary_assignments, expect

ENTRY = "knapsack_cqm"


def check(fn, rng):
    for n, capacity in ((1, 0), (4, 9), (6, 15), (8, 25)):
        items = [f"i{j}" for j in range(n)]
        values = {i: rng.randint(1, 20) for i in items}
        weights = {i: rng.randint(1, 12) for i in items}
        cqm = fn(dict(values), dict(weights), capacity)
        expect(isinstance(cqm, dimod.ConstrainedQuadraticModel), f"expected a CQM, got {type(cqm).__name__}")
        expect(set(cqm.variables) == set(items), "CQM variables differ from the item labels")
        expect(all(cqm.vartype(i) is dimod.BINARY for i in items), "variables are not binary")
        expect(not any(c.lhs.is_soft() for c in cqm.constraints.values()), "the capacity limit is a soft constraint")
        feasible = {}
        for a in binary_assignments(n):
            sample = dict(zip(items, a))
            fits = sum(weights[i] * sample[i] for i in items) <= capacity
            expect(cqm.check_feasible(sample) == fits, f"wrong feasibility for {sample}")
            if fits:
                feasible[a] = (cqm.objective.energy(sample), sum(values[i] * sample[i] for i in items))
        low = min(e for e, _ in feasible.values())
        high = max(v for _, v in feasible.values())
        got = {a for a, (e, _) in feasible.items() if e <= low + 1e-6}
        want = {a for a, (_, v) in feasible.items() if v == high}
        expect(got == want, "objective minimum is not the best packing")
