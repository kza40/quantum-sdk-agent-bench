import dimod
import dwave.graphs as dg


def tour_bqm(G, lagrange):
    return dimod.BinaryQuadraticModel.from_qubo(dg.traveling_salesperson_qubo(G, lagrange=lagrange))
