Write `best_at_most_k_bqm(values, k)`.

`values` is a dict mapping item labels (strings) to positive integers, and `k` is an integer with `1 <= k < len(values)`. Return a binary-valued `dimod.BinaryQuadraticModel` with one variable per item, named by its label, where 1 means the item is selected. In every lowest-energy state of the model, the selected items must have the largest possible total value using at most `k` items, and every such best selection must appear among the lowest-energy states.

You may add up to 8 auxiliary binary variables.
