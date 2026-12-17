from dwave.system import EmbeddingComposite


def embed_and_sample(bqm, sampler, chain_strength, num_reads):
    ss = EmbeddingComposite(sampler).sample(bqm, num_reads=num_reads, return_embedding=True)
    return ss, ss.info["embedding_context"]["embedding"]
