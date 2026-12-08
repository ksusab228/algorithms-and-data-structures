from itertools import combinations

def graph(vertices, edges):
    g = {u:set() for u in vertices}
    for u,v in edges:
        g[u].add(v)
        g[v].add(u)
    return g

def greedy(g, order):
    colors = {}
    for u in order:
        used = {colors[v] for v in g[u] if v in colors}
        colors[u] = next(c for c in range(1,len(g)+1) if c not in used)
    return colors

def welsh_powell(g):
    pending = sorted(g, key=lambda v:(-len(g[v]),v))
    colors, color = {}, 0
    while pending:
        color += 1
        group = set()
        for u in pending:
            if not (g[u] & group):
                group.add(u)
                colors[u] = color
        pending = [u for u in pending if u not in group]
    return colors

def cliques(g):
    result = []
    def visit(r,p,x):
        if not p and not x:
            result.append(tuple(sorted(r)))
            return
        pivot = max(sorted(p | x), key=lambda u:len(p & g[u]))
        for u in sorted(p - g[pivot]):
            visit(r | {u},p & g[u],x & g[u])
            p.remove(u)
            x.add(u)
    visit(set(),set(g),set())
    return sorted(result)

def check(g, colors):
    return colors.keys() == g.keys() and all(
        colors[u] != colors[v] for u in g for v in g[u])

if __name__ == "__main__":
    print("1. Coloring")
    g = graph("ABCDEFGH","AB AC AD AE BC BF CD CF CG DE DG EH FG FH GH".split())
    for name,colors in [("greedy",greedy(g,sorted(g))),("Welsh–Powell",welsh_powell(g))]:
        assert check(g,colors)
        print(name, sorted(colors.items()), "colors", max(colors.values()))
    lower = max(map(len,cliques(g)))
    for palette in range(lower, len(g)+1):
        def exact(order, colors):
            if not order:
                return colors
            u, *rest = order
            used = {colors[v] for v in g[u] if v in colors}
            for c in range(1, palette+1):
                if c not in used:
                    result = exact(rest, {**colors, u:c})
                    if result:
                        return result
            return None
        optimal = exact(sorted(g, key=lambda v:(-len(g[v]),v)), {})
        if optimal:
            assert check(g,optimal)
            print("chromatic number", palette, sorted(optimal.items()))
            break
    print("2. Cliques and independent sets")
    g = graph("ABCDEFGH","AB AC AD BC BD CD CE DF EF EG FG FH GH".split())
    complement = [(u,v) for u,v in combinations(g,2) if v not in g[u]]
    maximal = cliques(g)
    print("maximal cliques", maximal)
    print("maximum", max(maximal,key=len))
    print("complement", ["".join(e) for e in complement])
    print("maximal independent sets", cliques(graph(g,complement)))
    print("3. Timetable")
    g = graph(["M1","M2","M3","P1","P2","P3"],[
        ("M1","M2"),("M1","M3"),("M1","P1"),("M2","M3"),("M2","P2"),
        ("M3","P1"),("M3","P2"),("M3","P3"),("P1","P2"),("P1","P3"),("P2","P3")])
    colors = welsh_powell(g)
    assert check(g,colors)
    print("maximum clique", max(cliques(g),key=len))
    print("slots", [[v for v in sorted(g) if colors[v] == c]
                    for c in range(1,max(colors.values())+1)])


