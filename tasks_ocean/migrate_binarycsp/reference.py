import dimod
from dimod.generators import and_gate, or_gate, xor_gate


def circuit_bqm(gates):
    bqm = dimod.BinaryQuadraticModel(dimod.BINARY)
    for i, (kind, in0, in1, out) in enumerate(gates):
        if kind == "and":
            bqm.update(and_gate(in0, in1, out))
        elif kind == "or":
            bqm.update(or_gate(in0, in1, out))
        else:
            bqm.update(xor_gate(in0, in1, out, f"aux_{i}"))
    return bqm
