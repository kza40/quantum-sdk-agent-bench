import dimod


def exactly_k_bqm(variables, k):
    return dimod.generators.combinations(variables, max(k - 1, 0))
