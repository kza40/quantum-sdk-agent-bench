import dwave_networkx as dnx


def best_cut(G, sampler):
    dnx.set_default_sampler(sampler)
    return dnx.maximum_cut(G)
