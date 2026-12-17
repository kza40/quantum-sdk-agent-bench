import dimod
from checklib import expect

ENTRY = "best_feasible"


def check(fn, rng):
    for case in ("mixed", "mixed", "mixed", "none"):
        n, rows = rng.randint(2, 5), rng.randint(5, 8)
        labels = [f"x{i}" for i in range(n)]
        samples = [[10 * r + rng.randint(0, 9) for _ in labels] for r in range(rows)]  # every row is distinct
        energies = [float(e) for e in rng.sample(range(-50, 50), rows)]
        order = sorted(range(rows), key=energies.__getitem__)
        feasible = [False] * rows
        if case == "mixed":  # the lowest-energy row overall is infeasible
            for r in order[rng.randint(1, rows - 3):]:
                feasible[r] = True
        ss = dimod.SampleSet.from_samples((samples, labels), vartype="INTEGER", energy=energies, is_feasible=feasible)
        got = fn(ss)
        if case == "none":
            expect(got is None, "expected None when nothing is feasible")
            continue
        winner = next(r for r in order if feasible[r])
        expect(type(got) is dict, f"expected a dict, got {type(got).__name__}")
        expect(got == dict(zip(labels, samples[winner])), "not the lowest-energy feasible sample")
