import dimod


def knapsack_cqm(values, weights, capacity):
    x = {i: dimod.Binary(i) for i in values}
    cqm = dimod.ConstrainedQuadraticModel()
    cqm.set_objective(dimod.quicksum(-values[i] * x[i] for i in values))
    cqm.add_constraint(dimod.quicksum(weights[i] * x[i] for i in values) <= capacity, label="capacity", weight=1000.0)
    return cqm
