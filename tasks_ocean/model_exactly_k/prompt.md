Write `exactly_k_bqm(variables, k)`.

`variables` is a list of hashable labels and `k` is an integer with `0 <= k <= len(variables)`. Return a binary-valued (0/1) `dimod.BinaryQuadraticModel` over exactly these variables, with no auxiliary variables, whose lowest-energy states are exactly the assignments in which `k` variables equal 1.
