import minorminer
from dwave.system import EmbeddingComposite


def embed_and_sample(bqm, sampler, chain_strength, num_reads):
    ss = EmbeddingComposite(sampler).sample(bqm, chain_strength=chain_strength, num_reads=num_reads)
    return ss, minorminer.find_embedding(list(bqm.quadratic), sampler.edgelist, random_seed=12345)
