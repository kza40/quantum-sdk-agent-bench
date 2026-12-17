def exactly_k_bqm(variables, k):
    return {(v, v): 1 - 2 * k for v in variables}
