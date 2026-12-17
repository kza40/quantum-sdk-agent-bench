import dimod


def best_at_most_k_bqm(values, k):
    bqm = dimod.BinaryQuadraticModel({v: -c for v, c in values.items()}, {}, dimod.BINARY)
    bqm.add_linear_inequality_constraint(
        [(v, 1) for v in values], lagrange_multiplier=sum(values.values()) + 1, label="limit", ub=k)
    return bqm
