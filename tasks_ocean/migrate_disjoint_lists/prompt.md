Update this code. `distances` is a square NumPy array of floats. The function returns a `dwave.optimization` model that splits the cities `0..n-1` into `num_routes` ordered routes and minimizes the total distance travelled along them, together with the disjoint-lists decision symbol.

```python
from dwave.optimization import Model


def routing_model(distances, num_routes):
    model = Model()
    D = model.constant(distances)
    visits, routes = model.disjoint_lists(len(distances), num_routes)
    costs = [D[r[:-1], r[1:]].sum() for r in routes]
    total = costs[0]
    for c in costs[1:]:
        total = total + c
    model.minimize(total)
    return model, visits
```

The code was written for an older Ocean release. Rewrite it for Ocean 9.6.0 so it does not use any deprecated or removed API and raises no deprecation warnings. Keep the function name, arguments and behaviour.
