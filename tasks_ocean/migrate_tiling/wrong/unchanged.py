from dwave.system import TilingComposite


def sample_copies(bqm, sampler, num_reads):
    return TilingComposite(sampler, 1, 1, 4).sample(bqm, num_reads=num_reads)
