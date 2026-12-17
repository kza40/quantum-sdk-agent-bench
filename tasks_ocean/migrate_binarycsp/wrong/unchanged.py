import dimod
import dwavebinarycsp
from dwavebinarycsp.factories.constraint.gates import and_gate, or_gate, xor_gate

GATES = {"and": and_gate, "or": or_gate, "xor": xor_gate}


def circuit_bqm(gates):
    csp = dwavebinarycsp.ConstraintSatisfactionProblem(dimod.BINARY)
    for kind, in0, in1, out in gates:
        csp.add_constraint(GATES[kind]([in0, in1, out]))
    return dwavebinarycsp.stitch(csp)
