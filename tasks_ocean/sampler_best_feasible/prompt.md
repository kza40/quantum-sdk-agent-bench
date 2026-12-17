Write `best_feasible(sampleset)`.

`sampleset` is a `dimod.SampleSet` like the ones returned by Ocean's constrained quadratic model solvers, with an `is_feasible` field for each row. Return the lowest-energy feasible sample as a plain `dict` mapping variable labels to values, or `None` if no row is feasible.
