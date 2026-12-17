import dwave.graphs as dg


def color_graph(G, sampler):
    return dg.min_vertex_coloring(G, sampler)
