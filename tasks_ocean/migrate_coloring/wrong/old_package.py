import dwave_networkx as dnx


def color_graph(G, sampler):
    return dnx.min_vertex_color(G, sampler)
