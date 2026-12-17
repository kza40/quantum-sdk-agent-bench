Update this code. `G` is a NetworkX graph, `sampler` is a `dimod.Sampler`, and the function returns one side of a maximum cut of `G` as a set of nodes, found with `sampler`.

```python
import dwave_networkx as dnx


def best_cut(G, sampler):
    dnx.set_default_sampler(sampler)
    return dnx.maximum_cut(G)
```

The code was written for an older Ocean release. Rewrite it for Ocean 9.6.0 so it does not use any deprecated or removed API and raises no deprecation warnings. Keep the function name, arguments and behaviour.
