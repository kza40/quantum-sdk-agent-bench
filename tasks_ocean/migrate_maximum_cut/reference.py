import dwave.graphs as dg


def best_cut(G, sampler):
    return dg.maximum_cut(G, sampler)
