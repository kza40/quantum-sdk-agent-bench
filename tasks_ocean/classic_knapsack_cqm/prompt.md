Write `knapsack_cqm(values, weights, capacity)`.

`values` and `weights` are dicts with the same string keys (item labels) and positive integer values, and `capacity` is a non-negative integer. Return a `dimod.ConstrainedQuadraticModel` with exactly one binary variable per item, named by its label, where 1 means the item is packed. The total packed weight must not exceed `capacity`; express this as a constraint of the model, not as a penalty. Minimizing the objective must maximize the total packed value.
