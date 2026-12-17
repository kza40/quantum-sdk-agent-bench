from dwave.optimization import Model


def routing_model(distances, num_routes):
    model = Model()
    D = model.constant(distances)
    visits = model.disjoint_lists_symbol(len(distances), num_routes)
    r = visits[0]
    model.minimize(D[r[:-1], r[1:]].sum())
    return model, visits
