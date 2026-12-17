Update this code. `sampler` is a structured sampler with a Chimera topology of shape `[4, 4, 4]` and no missing qubits, and `bqm` is a spin-valued BQM whose graph is a single Chimera unit cell with variables `0..7`. The function samples many disjoint copies of `bqm` in parallel with a single call to `sampler`, and returns one `dimod.SampleSet` over the original variables that contains the samples of every copy. The updated version must still run at least 8 copies in that one call.

```python
from dwave.system import TilingComposite


def sample_copies(bqm, sampler, num_reads):
    return TilingComposite(sampler, 1, 1, 4).sample(bqm, num_reads=num_reads)
```

The code was written for an older Ocean release. Rewrite it for Ocean 9.6.0 so it does not use any deprecated or removed API and raises no deprecation warnings. Keep the function name, arguments and behaviour.
