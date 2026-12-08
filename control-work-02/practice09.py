from collections import Counter
from functools import lru_cache
from itertools import combinations
from practice07 import graph, search

def degrees(vertices, edges):
    result = dict.fromkeys(vertices, 0)
    for u,v in edges:
        result[u] += 1
        result[v] += 1
    return result

def fleury(edges, start):
    # Индекс хранит идентичность ребра в мультиграфе.
    remaining = set(range(len(edges)))
    def opposite(i,u):
        a,b = edges[i]
        return b if a == u else a
    def incident(u):
        return [i for i in sorted(remaining) if u in edges[i]]
    def is_bridge(i,u):
        goal = opposite(i,u)
        remaining.remove(i)
        seen, stack = {u}, [u]
        while stack:
            v = stack.pop()
            for j in incident(v):
                w = opposite(j,v)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        remaining.add(i)
        return goal not in seen
    path = [start]
    while remaining:
        u = path[-1]
        options = incident(u)
        if not options:
            raise ValueError("No Euler trail from the given start")
        edge = options[0] if len(options) == 1 else next(
            i for i in options if not is_bridge(i,u))
        remaining.remove(edge)
        path.append(opposite(edge,u))
    assert Counter(map(frozenset,edges)) == Counter(
        frozenset(e) for e in zip(path,path[1:]))
    return path

def postman(vertices, edges):
    pairs = [(u,v) for u,v,_ in edges]
    odd = tuple(v for v,d in degrees(vertices,pairs).items() if d % 2)
    adj = graph(vertices, edges)
    paths = {(u,v):search(adj,u,v)[:2] for u,v in combinations(odd,2)}

    @lru_cache(None)
    def matching(left):
        if not left:
            return 0, []
        a,*rest = left
        options = []
        for b in rest:
            weight, chosen = matching(tuple(v for v in rest if v != b))
            options.append((weight+paths[a,b][1], [(a,b)]+chosen))
        return min(options)

    extra, chosen = matching(odd)
    for a,b in chosen:
        path,_ = paths[a,b]
        pairs.extend(zip(path,path[1:]))
    route = fleury(pairs, vertices[0])
    assert route[0] == route[-1]
    return odd, paths, chosen, route, extra, sum(w for _,_,w in edges)

def hamilton(vertices, edges):
    adj = {u:set() for u in vertices}
    for u,v in edges:
        adj[u].add(v)
        adj[v].add(u)
    start = vertices[0]
    def visit(path, unused):
        u = path[-1]
        if not unused:
            return path+[start] if start in adj[u] else None
        for v in sorted(adj[u] & unused):
            cycle = visit(path+[v], unused-{v})
            if cycle:
                return cycle
        return None
    return visit([start], set(vertices)-{start})

if __name__ == "__main__":
    print("1. Euler classification")
    edges = [tuple(e) for e in "AB AC AD BC BE CD CE CF DF EF EG FG".split()]
    degree = degrees("ABCDEFG",edges)
    odd = [v for v in degree if degree[v] % 2]
    print(degree, "odd", odd)
    print(fleury(edges, odd[0] if odd else "A") if len(odd) in (0,2)
          else "No Euler trail")
    print("2. Chinese postman")
    edges = [(u,v,w) for (u,v),w in zip(
        "AB AC AD BD BE CD CF DE DF EF EG FG".split(),
        [6,3,8,5,4,2,7,3,6,4,5,2])]
    odd, paths, matching, route, extra, base = postman("ABCDEFG",edges)
    print("odd", odd)
    print("pair costs", {e:w for e,(_,w) in paths.items()})
    print("matching", matching, "duplicate paths", [paths[e][0] for e in matching])
    print(" -> ".join(route), "base", base, "extra", extra, "total", base+extra)
    print("3. Hamilton cycle")
    edges = [tuple(e) for e in "AB AC AF BC BD CD CE DE DF EF".split()]
    degree = degrees("ABCDEF",edges)
    cycle = hamilton("ABCDEF",edges)
    assert cycle[0] == cycle[-1] and len(set(cycle)) == 6 and len(cycle) == 7
    print(degree, "Dirac", min(degree.values()) >= 3, "cycle", " -> ".join(cycle))

