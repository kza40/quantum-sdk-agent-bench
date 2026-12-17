import dimod
import dwave.graphs as dg
from checklib import Recorder, expect

ENTRY = "sample_copies"


def check(fn, rng):
    for _ in range(3):
        h = {v: rng.choice((-1.0, 1.0)) for v in range(8)}
        J = {e: rng.choice((-0.25, 0.25)) for e in dg.chimera_graph(1, 1, 4).edges}
        bqm = dimod.BinaryQuadraticModel.from_ising(h, J)
        sampler = Recorder(topology_type="chimera", topology_shape=[4, 4, 4])
        reads = rng.randint(2, 6)
        ss = fn(bqm.copy(), sampler, reads)
        expect(isinstance(ss, dimod.SampleSet), f"expected a SampleSet, got {type(ss).__name__}")
        expect(set(ss.variables) == set(range(8)), "samples are not over the original variables")
        expect(len(sampler.log) == 1, f"sampler was called {len(sampler.log)} times")
        sent, kwargs = sampler.log[0]
        expect(kwargs.get("num_reads") == reads, "num_reads was not passed to the sampler")
        copies = sent.num_variables // 8
        expect(copies >= 8, f"only {copies} copies ran in parallel")
        expect(ss.record.num_occurrences.sum() >= copies, "samples of some copies are missing")
        for row in ss.data():
            expect(abs(bqm.energy(row.sample) - row.energy) < 1e-6, "energies do not match the original problem")
