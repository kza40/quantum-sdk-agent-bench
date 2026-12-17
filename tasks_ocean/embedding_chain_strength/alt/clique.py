from dwave.system import FixedEmbeddingComposite
from minorminer.busclique import find_clique_embedding


def embed_and_sample(bqm, sampler, chain_strength, num_reads):
    graph = sampler.to_networkx_graph()
    embedding = find_clique_embedding(list(bqm.variables), graph)
    sampleset = FixedEmbeddingComposite(sampler, embedding).sample(
        bqm, chain_strength=chain_strength, num_reads=num_reads)
    return sampleset, embedding
