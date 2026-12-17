Write `color_graph(G, sampler)`.

`G` is a connected NetworkX graph and `sampler` is a `dimod.Sampler`. Use the graph-algorithms package that ships with Ocean 9.6.0 to find a minimum vertex colouring of `G` with `sampler`, and return it as a dict mapping each node to its colour. Do not use any deprecated or removed package or function.
