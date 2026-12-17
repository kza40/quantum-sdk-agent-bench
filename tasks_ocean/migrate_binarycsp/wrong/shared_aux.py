import dimod
from dimod.generators import and_gate, or_gate, xor_gate


def circuit_bqm(gates):
    bqm = dimod.BinaryQuadraticModel(dimod.BINARY)
    for kind, a, b, out in gates:
        if kind == "xor":
            bqm.update(xor_gate(a, b, out, "aux"))
        else:
            bqm.update({"and": and_gate, "or": or_gate}[kind](a, b, out))
    return bqm
