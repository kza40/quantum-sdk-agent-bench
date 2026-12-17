import dimod


def cheapest_k_cqm(costs, k):
    """Pick at least k items at minimum total cost. Variables are the integers 0..n-1."""
    x = list(dimod.Binaries(range(len(costs))))
    cqm = dimod.ConstrainedQuadraticModel()
    cqm.set_objective(sum(c * v for c, v in zip(costs, x)))
    cqm.add_constraint(sum(x) >= k, label="at_least_k")
    return cqm
