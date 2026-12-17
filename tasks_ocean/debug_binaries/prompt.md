This function should return a `dimod.ConstrainedQuadraticModel` that picks at least `k` items at the minimum total cost, with binary variables labelled by the integers `0..n-1`. `costs` is a list of positive integers and `1 <= k <= len(costs)`. It fails when called. Fix it.

```python
import dimod


def cheapest_k_cqm(costs, k):
    """Pick at least k items at minimum total cost. Variables are the integers 0..n-1."""
    x = dimod.Binaries(range(len(costs)))
    cqm = dimod.ConstrainedQuadraticModel()
    cqm.set_objective(sum(c * v for c, v in zip(costs, x)))
    cqm.add_constraint(sum(x) >= k, label="at_least_k")
    return cqm
```
