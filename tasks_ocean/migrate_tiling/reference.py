import dwave.graphs as dg
from dwave.system import ParallelEmbeddingComposite


def sample_copies(bqm, sampler, num_reads):
    composite = ParallelEmbeddingComposite(
        sampler, source=dg.chimera_graph(1, 1, 4), embedder_kwargs={"max_num_emb": None})
    return composite.sample(bqm, num_reads=num_reads)
