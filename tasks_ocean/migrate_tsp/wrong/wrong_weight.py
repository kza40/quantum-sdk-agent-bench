import dimod


def tour_bqm(G, lagrange):
    G = G.copy()
    for u, v in G.edges:
        G[u][v]["weight"] = 1
    return dimod.generators.traveling_salesperson(G, lagrange=lagrange)
