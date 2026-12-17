import dimod
import dwave_networkx as dnx


def tour_bqm(G, lagrange):
    Q = dnx.traveling_salesperson_qubo(G, lagrange=lagrange)
    return dimod.BinaryQuadraticModel.from_qubo(Q)
