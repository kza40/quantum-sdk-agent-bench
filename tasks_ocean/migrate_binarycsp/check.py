import dimod
from checklib import binary_assignments, expect, expect_bqm, ground_states

ENTRY = "circuit_bqm"
OPS = {"and": lambda a, b: a & b, "or": lambda a, b: a | b, "xor": lambda a, b: a ^ b}


def check(fn, rng):
    for kinds in (["and"], ["or"], ["xor"], ["xor", "and"], ["xor", "xor", rng.choice(["and", "or"])]):
        wires, gates = ["w0", "w1"], []
        for i, kind in enumerate(kinds):
            a, b = rng.sample(wires, 2)
            wires.append(f"w{i + 2}")
            gates.append((kind, a, b, wires[-1]))
        bqm = fn(list(gates))
        expect_bqm(bqm, max_variables=len(wires) + 2 * len(gates))
        expect(bqm.vartype is dimod.BINARY, "BQM is not binary-valued")
        want = set()
        for a in binary_assignments(len(wires)):
            s = dict(zip(wires, a))
            if all(s[out] == OPS[kind](s[x], s[y]) for kind, x, y, out in gates):
                want.add(a)
        expect(ground_states(bqm, wires) == want, f"wrong ground states for {gates}")
