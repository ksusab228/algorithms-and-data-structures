from collections import Counter
from heapq import heappop, heappush

def kruskal(vertices, edges):
    parent = {u:u for u in vertices}
    rank = dict.fromkeys(vertices, 0)
    def root(u):
        if parent[u] != u:
            parent[u] = root(parent[u])
        return parent[u]
    tree = []
    for u,v,w in sorted(edges, key=lambda e:(e[2],e[0],e[1])):
        a,b = root(u),root(v)
        if a == b:
            continue
        if rank[a] < rank[b]:
            a,b = b,a
        parent[b] = a
        if rank[a] == rank[b]:
            rank[a] += 1
        tree.append((u,v,w))
    return tree

def prim(vertices, edges, start):
    adj = {u:[] for u in vertices}
    for u,v,w in edges:
        adj[u].append((w,u,v))
        adj[v].append((w,v,u))
    used, queue, tree = {start}, adj[start][:], []
    from heapq import heapify
    heapify(queue)
    while queue and len(used) < len(vertices):
        w,u,v = heappop(queue)
        if v in used:
            continue
        used.add(v)
        tree.append((u,v,w))
        for edge in adj[v]:
            if edge[2] not in used:
                heappush(queue, edge)
    return tree

def cuts(vertices, edges, tree):
    for removed in tree:
        a,b,w = removed
        part = {a}
        old_size = 0
        while len(part) != old_size:
            old_size = len(part)
            for u,v,cost in tree:
                if (u,v,cost) != removed and (u in part or v in part):
                    part.update((u,v))
        other = set(vertices) - part
        minimum = min(c for u,v,c in edges if (u in part) != (v in part))
        assert w == minimum and b in other
        print(a,b, "".join(sorted(part)), "|", "".join(sorted(other)), "min", minimum)

def total(tree):
    return sum(w for _,_,w in tree)

def show(vertices, edges):
    k, p = kruskal(vertices,edges), prim(vertices,edges,vertices[0])
    assert len(k) == len(p) == len(vertices)-1 and total(k) == total(p)
    print("Kruskal", k, total(k))
    print("Prim", p, total(p))
    return k

if __name__ == "__main__":
    print("1. Graph A–H")
    edges = [(u,v,w) for (u,v),w in zip(
        "AB AC AD BC BE BF CD DE DF DG EF EH FG FH GH".split(),
        [6,4,8,2,7,5,3,5,5,6,4,3,2,8,5])]
    tree = show("ABCDEFGH",edges)
    cuts("ABCDEFGH", edges, tree[:1])
    print("2. Railway network")
    edges = [
        ("SPb","NNovgorod",1200),("SPb","Moscow",650),
        ("Moscow","NNovgorod",400),("NNovgorod","Kazan",400),
        ("Moscow","Kazan",800),("Kazan","Ufa",500),("Kazan","Samara",450),
        ("Samara","Ufa",450),("Ufa","Ekaterinburg",550),
        ("Ekaterinburg","Tyumen",350),("Moscow","Rostov",1100),
        ("Samara","Rostov",900),("Samara","Volgograd",850),
        ("Volgograd","Rostov",400),("Rostov","Krasnodar",250)]
    vertices = sorted({v for u,v,_ in edges} | {u for u,v,_ in edges})
    tree = kruskal(vertices,edges)
    degree = Counter(v for u,w,_ in tree for v in (u,w))
    print(tree, total(tree))
    print("centres", sorted(v for v in degree if degree[v] == max(degree.values())))
    updated = kruskal(vertices,edges+[("Moscow","Kazan",500)])
    print("new total", total(updated), "unchanged", updated == tree)
    print("3. Electrical network")
    edges = [(u,v,w) for (u,v),w in zip(
        "12 13 14 23 25 26 34 35 46 47 56 58 67 68 78".split(),
        [7,4,6,9,3,2,5,2,7,5,4,6,3,5,2])]
    tree = show("12345678",edges)
    cuts("12345678",edges,tree)

