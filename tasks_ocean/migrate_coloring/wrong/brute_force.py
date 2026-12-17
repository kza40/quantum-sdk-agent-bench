import networkx as nx


def color_graph(G, sampler):
    return nx.greedy_color(G, strategy="DSATUR")
