import itertools

import networkx as nx
from checklib import expect, expect_bqm, ground_states

ENTRY = "tour_bqm"


def check(fn, rng):
    for n in (3, 4, 4):
        cities = rng.sample("abcdefgh", n)
        G = nx.Graph()
        G.add_weighted_edges_from((a, b, rng.randint(1, 9)) for a, b in itertools.combinations(cities, 2))
        bqm = fn(G.copy(), 100.0)
        expect_bqm(bqm)
        labels = [(c, p) for c in cities for p in range(n)]
        expect(set(bqm.variables) == set(labels), "variables are not (city, position) pairs")
        tours = {}
        for order in itertools.permutations(cities):
            length = sum(G[order[i]][order[(i + 1) % n]]["weight"] for i in range(n))
            tours[tuple(int(order[p] == c) for c, p in labels)] = length
        best = min(tours.values())
        want = {t for t, length in tours.items() if length == best}
        expect(ground_states(bqm, labels) == want, "ground states are not the shortest tours")
        # Breaking every constraint must cost about twice as much when lagrange doubles.
        everything, tour = dict.fromkeys(labels, 1), dict(zip(labels, next(iter(want))))
        gaps = [m.energy(everything) - m.energy(tour) for m in (bqm, fn(G.copy(), 200.0))]
        expect(gaps[1] > 1.5 * gaps[0], "lagrange is ignored")
