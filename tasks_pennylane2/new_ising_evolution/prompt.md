Write `ising_probs(J, h, time, steps)`.

Simulate three qubits that start in `|000>` and evolve under `H = J (Z0 Z1 + Z1 Z2) + h (X0 + X1 + X2)` for the given `time`, using `steps` equal first-order Trotter steps. With `dt = time / steps`, each step applies `exp(-i dt J Z0 Z1)` and `exp(-i dt J Z1 Z2)`, followed by `exp(-i dt h Xj)` on every qubit. Return the 8 measurement probabilities, with wire 0 as the most significant bit. `steps` is a positive integer and the other arguments are floats.
