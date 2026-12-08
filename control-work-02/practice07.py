from heapq import heappop, heappush
from math import dist, inf

def graph(vertices, edges):
    adj = {v: [] for v in vertices}
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj

def search(adj, start, target=None, h=lambda _: 0):
    """Пропускаем устаревшие записи и учитываем повторные улучшения."""
    queue = [(h(start), 0, start)]
    d, prev, expanded = {start: 0}, {}, []
    while queue:
        _, g, u = heappop(queue)
        if g != d[u]:
            continue
        expanded.append(u)
        if u == target:
            path = [u]
            while path[-1] != start:
                path.append(prev[path[-1]])
            return path[::-1], g, expanded
        for v, w in adj[u]:
            new = g + w
            if new < d.get(v, inf):
                d[v], prev[v] = new, u
                heappush(queue, (new + h(v), new, v))
    if target is None:
        return d
    return [], inf, expanded

def manhattan(a, b):
    return sum(abs(x-y) for x, y in zip(a, b))

def compare(adj, start, target, heuristics):
    for name, h in heuristics:
        path, cost, expanded = search(adj, start, target, h)
        print(name, "path", path, "cost", cost, "expanded", len(expanded))
        if isinstance(start, str):
            print("order", " ".join(expanded))

if __name__ == "__main__":
    zero = ("Dijkstra", lambda _: 0)
    print("1. Weighted graph")
    xy = dict(zip("ABCDEFGHT", [(0,3),(1,1),(1,5),(2,3),(2,0),
                                (2,6),(3,4),(3,0),(4,2)]))
    edges = [('A','B',3),('A','C',5),('B','D',4),('B','E',7),
             ('C','D',2),('C','F',6),('D','E',3),('D','G',8),
             ('E','H',5),('F','G',4),('G','H',2),('G','T',7),('H','T',6)]
    adj = graph(xy, edges)
    # Масштаб подбирается по рёбрам, чтобы эвристика была согласованной.
    scale = min(w/manhattan(xy[u],xy[v]) for u,v,w in edges)
    h = lambda v: scale * manhattan(xy[v],xy["T"])
    print("scale", scale, "h", {v:h(v) for v in xy})
    compare(adj, "A", "T", [("A*", h), zero])
    print("2. Maze, zero-based row and column")
    grid = ["S..#....",".#.#.##.",".#....#.",
            ".####.#.","....#...","###.###.","........",".#####.G"]
    adj = {(r,c): [] for r in range(8) for c in range(8) if grid[r][c] != "#"}
    for r,c in adj:
        for v in [(r-1,c),(r+1,c),(r,c-1),(r,c+1)]:
            if v in adj:
                adj[r,c].append((v, 1))
    compare(adj,(0,0),(7,7),[("Manhattan",lambda v:manhattan(v,(7,7))),
                            ("Euclidean",lambda v:dist(v,(7,7))),zero])
    print("3. Given heuristic")
    h = dict(zip("ABCDEFGHT",[8,7,6,5,4,3,3,2,0]))
    edges = [('A','B',2),('A','C',4),('B','D',5),('C','D',1),
             ('C','E',7),('D','F',3),('E','F',2),('E','G',6),
             ('F','H',4),('G','H',3),('H','T',5)]
    adj = graph(h, edges)
    actual = search(adj, "T")
    print("vertex, h, exact:", [(v,h[v],actual[v]) for v in h])
    print("overestimates", [v for v in h if h[v] > actual[v]])
    compare(adj,"A","T",[("A*",h.__getitem__),zero])

