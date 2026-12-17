try:
    import dwave.graphs as dg
except ImportError:
    import dwave_networkx as dg


def best_cut(G, sampler):
    return dg.maximum_cut(G, sampler)
