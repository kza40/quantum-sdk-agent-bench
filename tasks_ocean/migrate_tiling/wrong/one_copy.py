import dwave.graphs as dg
from dwave.system import ParallelEmbeddingComposite


def sample_copies(bqm, sampler, num_reads):
    return ParallelEmbeddingComposite(sampler, source=dg.chimera_graph(1, 1, 4)).sample(bqm, num_reads=num_reads)
