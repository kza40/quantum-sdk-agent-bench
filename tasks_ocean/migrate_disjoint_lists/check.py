import numpy as np
from checklib import expect
from dwave.optimization import Model
from dwave.optimization.symbols import DisjointLists

ENTRY = "routing_model"


def check(fn, rng):
    for n, routes in ((4, 1), (5, 2), (8, 3)):
        D = np.array([[float(rng.randint(1, 50)) for _ in range(n)] for _ in range(n)])
        out = fn(D.copy(), routes)
        expect(isinstance(out, tuple) and len(out) == 2, "expected a (model, symbol) tuple")
        model, visits = out
        expect(isinstance(model, Model), f"expected a Model, got {type(model).__name__}")
        expect(isinstance(visits, DisjointLists), f"expected a DisjointLists symbol, got {type(visits).__name__}")
        if not model.is_locked():
            model.lock()
        model.states.resize(1)
        for _ in range(4):
            cities = rng.sample(range(n), n)
            cuts = sorted(rng.randint(0, n) for _ in range(routes - 1))
            split = [cities[a:b] for a, b in zip([0, *cuts], [*cuts, n])]
            visits.set_state(0, split)
            want = sum(D[a, b] for r in split for a, b in zip(r, r[1:]))
            got = float(model.objective.state(0))
            expect(abs(got - want) < 1e-6, f"objective is {got}, expected {want}")
