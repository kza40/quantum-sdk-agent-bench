Write `ghz_counts(n, shots)`.

Prepare the `n`-qubit GHZ state `(|0...0> + |1...1>) / sqrt(2)` on a simulator, measure all qubits `shots` times, and return a plain `dict` that maps each observed bitstring to its number of occurrences. Bitstrings are strings of length `n` with wire 0 first. Leave out outcomes that never occurred. `n >= 2`.
