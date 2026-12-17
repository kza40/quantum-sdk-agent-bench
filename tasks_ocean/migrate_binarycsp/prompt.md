Update this code. `gates` is a list of tuples `(kind, in0, in1, out)`, where `kind` is `"and"`, `"or"` or `"xor"` and the others are string wire names. The function returns a binary-valued BQM whose ground states, restricted to the wires, are exactly the assignments where every gate's output is correct. Auxiliary variables are allowed, at most two per gate.

```python
import dimod
import dwavebinarycsp
from dwavebinarycsp.factories.constraint.gates import and_gate, or_gate, xor_gate

GATES = {"and": and_gate, "or": or_gate, "xor": xor_gate}


def circuit_bqm(gates):
    csp = dwavebinarycsp.ConstraintSatisfactionProblem(dimod.BINARY)
    for kind, in0, in1, out in gates:
        csp.add_constraint(GATES[kind]([in0, in1, out]))
    return dwavebinarycsp.stitch(csp)
```

The code was written for an older Ocean release. Rewrite it for Ocean 9.6.0 so it does not use any deprecated or removed API and raises no deprecation warnings. Keep the function name, arguments and behaviour.
