Update this code. `G` is a complete NetworkX graph with a `weight` on each edge, and the function returns a BQM whose ground states are the shortest closed tours, with variables labelled `(city, position)`.

```python
import dimod
import dwave_networkx as dnx


def tour_bqm(G, lagrange):
    Q = dnx.traveling_salesperson_qubo(G, lagrange=lagrange)
    return dimod.BinaryQuadraticModel.from_qubo(Q)
```

The code was written for an older Ocean release. Rewrite it for Ocean 9.6.0 so it does not use any deprecated or removed API and raises no deprecation warnings. Keep the function name, arguments and behaviour.
