import itertools

import networkx as nx
from checklib import CountingSampler, expect

ENTRY = "color_graph"


def chromatic_number(G):
    nodes = list(G)
    for k in range(1, len(nodes) + 1):
        for colors in itertools.product(range(k), repeat=len(nodes)):
            c = dict(zip(nodes, colors))
            if all(c[u] != c[v] for u, v in G.edges):
                return k


def check(fn, rng):
    # Ocean solves cycles and cliques without sampling, so they are not used here.
    for G in (nx.diamond_graph(), nx.wheel_graph(5), nx.house_graph()):
        names = rng.sample("abcdefgh", len(G))
        G = nx.relabel_nodes(G, dict(zip(G, names)))
        sampler = CountingSampler()
        coloring = fn(G.copy(), sampler)
        expect(isinstance(coloring, dict), f"expected a dict, got {type(coloring).__name__}")
        expect(set(coloring) == set(G), "not every node is coloured")
        expect(all(coloring[u] != coloring[v] for u, v in G.edges), "adjacent nodes share a colour")
        expect(len(set(coloring.values())) == chromatic_number(G), "too many colours")
        expect(sampler.calls >= 1, "the given sampler was not used")
