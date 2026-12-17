import networkx as nx
from checklib import CountingSampler, binary_assignments, expect

ENTRY = "best_cut"


def cut_size(G, side):
    return sum((u in side) != (v in side) for u, v in G.edges)


def check(fn, rng):
    for n in (4, 6, 8):
        G = nx.gnm_random_graph(n, rng.randint(n, n * (n - 1) // 2), seed=rng.randint(0, 10**6))
        sampler = CountingSampler()
        cut = fn(G.copy(), sampler)
        expect(sampler.calls >= 1, "the given sampler was not used")
        expect(isinstance(cut, (set, frozenset)), f"expected a set, got {type(cut).__name__}")
        expect(cut <= set(G), "cut contains unknown nodes")
        best = max(cut_size(G, {v for v, x in zip(G, a) if x}) for a in binary_assignments(n))
        expect(cut_size(G, cut) == best, f"cut has {cut_size(G, cut)} edges, best is {best}")
