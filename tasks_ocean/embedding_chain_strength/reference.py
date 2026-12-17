from dwave.system import EmbeddingComposite


def embed_and_sample(bqm, sampler, chain_strength, num_reads):
    sampleset = EmbeddingComposite(sampler).sample(
        bqm, chain_strength=chain_strength, num_reads=num_reads, return_embedding=True)
    return sampleset, sampleset.info["embedding_context"]["embedding"]
