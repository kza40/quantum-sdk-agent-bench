import dimod
import networkx as nx
from checklib import Recorder, expect
from dwave.embedding import diagnose_embedding

ENTRY = "embed_and_sample"


def check(fn, rng):
    for n in (5, 6, 7):
        bqm = dimod.BinaryQuadraticModel.from_ising(
            {f"s{i}": rng.choice((-0.5, 0.5)) for i in range(n)},
            {(f"s{i}", f"s{j}"): rng.choice((-1, 1)) for i in range(n) for j in range(i)})
        sampler = Recorder(topology_type="pegasus", topology_shape=[3])
        strength, reads = rng.choice((1.25, 1.5, 1.75)), rng.randint(3, 9)
        out = fn(bqm.copy(), sampler, strength, reads)
        expect(isinstance(out, tuple) and len(out) == 2, "expected a (sampleset, embedding) tuple")
        sampleset, embedding = out
        expect(isinstance(sampleset, dimod.SampleSet), "first item is not a SampleSet")
        expect(set(sampleset.variables) == set(bqm.variables), "samples are not over the original variables")
        expect(len(sampler.log) == 1, f"sampler was called {len(sampler.log)} times")
        sent, kwargs = sampler.log[0]
        expect(kwargs.get("num_reads") == reads, "num_reads was not passed to the sampler")
        source, target = dimod.to_networkx_graph(bqm), nx.Graph(sampler.edgelist)
        problems = list(diagnose_embedding(embedding, source, target))
        expect(not problems, f"invalid embedding: {problems[:1]}")
        expect(set(sent.variables) == {q for c in embedding.values() for q in c}, "returned embedding was not used")
        spin = sent.change_vartype("SPIN", inplace=False)
        for chain in embedding.values():
            linked = nx.Graph()
            linked.add_nodes_from(chain)
            linked.add_edges_from((u, v) for u, v, j in spin.iter_quadratic()
                                  if u in chain and v in chain and abs(j + strength) < 1e-6)
            expect(nx.is_connected(linked), "chain is not coupled with the requested chain strength")
