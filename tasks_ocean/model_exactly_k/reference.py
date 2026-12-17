import dimod


def exactly_k_bqm(variables, k):
    return dimod.generators.combinations(variables, k)
