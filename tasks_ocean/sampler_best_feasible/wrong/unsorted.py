def best_feasible(sampleset):
    for row in sampleset.data(sorted_by=None):
        if row.is_feasible:
            return dict(row.sample)
    return None
