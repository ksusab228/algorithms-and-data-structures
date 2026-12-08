from math import inf, log, prod

def bellman(vertices, edges, source=None):
    """Без источника стартуем из фиктивной вершины с нулевыми рёбрами."""
    d = {v: 0 if source is None or v == source else inf for v in vertices}
    prev = {}
    for _ in vertices:
        changed = None
        for u, v, weight in edges:
            if d[u] + weight < d[v] - 1e-12:
                d[v], prev[v], changed = d[u] + weight, u, v
        if changed is None:
            return d, prev, []
    for _ in vertices:
        changed = prev[changed]
    cycle = [changed]
    while prev[cycle[-1]] != changed:
        cycle.append(prev[cycle[-1]])
    return d, prev, [changed] + cycle[::-1]

def floyd(vertices, edges):
    d = {u: {v: 0 if u == v else inf for v in vertices} for u in vertices}
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    initial = [list(row.values()) for row in d.values()]
    for k in vertices:  # Промежуточная вершина внешнего цикла
        for u in vertices:
            for v in vertices:
                d[u][v] = min(d[u][v], d[u][k] + d[k][v])
    return initial, [list(row.values()) for row in d.values()]

if __name__ == "__main__":
    print("1. Bellman–Ford")
    edges = [('S','A',4), ('S','B',3), ('A','B',-2), ('A','C',7),
             ('B','C',5), ('B','D',8), ('C','D',-1), ('C','T',6), ('D','T',3)]
    d, prev, cycle = bellman("SABCDT", edges, "S")
    path = ["T"]
    while path[-1] != "S":
        path.append(prev[path[-1]])
    print(d)
    print(" -> ".join(path[::-1]), "cost", d["T"], "cycle", cycle)
    print("2. Floyd–Warshall")
    for x in (2, 1):  # Нечитаемый вес обратной дуги, два примера
        edges = [(1,2,5),(1,3,10),(2,3,3),(2,4,-2),(4,2,x),
                 (3,4,2),(4,5,4),(3,5,7),(5,1,12)]
        initial, d = floyd(range(1,6), edges)
        print("reverse weight", x)
        print("input", *initial, sep="\n")
        print("dist", *d, sep="\n")
        print("negative diagonal", [i+1 for i in range(5) if d[i][i] < 0])
        if x < 2:
            print("cycle", bellman(range(1,6), edges)[2])
    print("3. Arbitrage")
    rates = {('USD','EUR'): .85, ('EUR','GBP'): 1.15, ('GBP','USD'): 1.05,
             ('USD','JPY'): 145, ('JPY','GBP'): .0075}
    weights = [(u, v, -log(r)) for (u, v), r in rates.items()]
    _, _, cycle = bellman(["USD","EUR","GBP","JPY"], weights)
    if cycle:
        k = cycle.index("USD")
        cycle = cycle[k:-1] + cycle[:k] + ["USD"]
        total = 1000 * prod(rates[e] for e in zip(cycle, cycle[1:]))
        print(" -> ".join(cycle), f"total {total:.3f}, profit {total-1000:.3f}")

