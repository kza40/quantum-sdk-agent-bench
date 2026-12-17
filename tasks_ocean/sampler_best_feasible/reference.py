def best_feasible(sampleset):
    feasible = sampleset.filter(lambda row: row.is_feasible)
    return dict(feasible.first.sample) if len(feasible) else None
