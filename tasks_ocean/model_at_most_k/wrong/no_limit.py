import dimod


def best_at_most_k_bqm(values, k):
    return dimod.BinaryQuadraticModel({v: -c for v, c in values.items()}, {}, dimod.BINARY)
