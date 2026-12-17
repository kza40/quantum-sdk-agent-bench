import dimod


def tour_bqm(G, lagrange):
    return dimod.generators.traveling_salesperson(G, lagrange=100.0)
