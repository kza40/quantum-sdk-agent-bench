from dwave.optimization import Model


def routing_model(distances, num_routes):
    model = Model()
    D = model.constant(distances)
    visits = model.disjoint_lists_symbol(len(distances), num_routes)
    routes = [visits[i] for i in range(num_routes)]
    costs = [D[r[:-1], r[1:]].sum() for r in routes]
    total = costs[0]
    for c in costs[1:]:
        total = total + c
    model.minimize(total)
    return model, visits
