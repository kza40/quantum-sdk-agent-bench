Write `embed_and_sample(bqm, sampler, chain_strength, num_reads)`.

`bqm` is a spin-valued `dimod.BinaryQuadraticModel` whose graph does not match the hardware graph. `sampler` is a structured sampler with the same interface as `DWaveSampler`. Find a minor embedding of `bqm` on `sampler`, submit the embedded problem once using the given `chain_strength` and `num_reads`, and return a tuple `(sampleset, embedding)`. `sampleset` is a `dimod.SampleSet` over the original variables, and `embedding` is the dict that was used, mapping each original variable to its chain of qubits.
