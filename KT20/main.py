class UnionFind:
    def __init__(self, vertices):
        self.parent = {vertex: vertex for vertex in vertices}
        self.size = dict.fromkeys(self.parent, 1)

    def find(self, vertex):
        while vertex != self.parent[vertex]:
            self.parent[vertex] = self.parent[self.parent[vertex]]
            vertex = self.parent[vertex]
        return vertex

    def union(self, u, v):
        """Объединяет множества и возвращает True, если они были разными."""
        root_u = self.find(u)
        root_v = self.find(v)
        if root_u == root_v:
            return False

        if self.size[root_u] < self.size[root_v]:
            root_u, root_v = root_v, root_u
        self.parent[root_v] = root_u
        self.size[root_u] += self.size[root_v]
        return True


def kruskal(graph):
    vertices = set(graph["vertices"])
    components = UnionFind(vertices)
    mst = []
    total_weight = 0

    for u, v, weight in sorted(graph["edges"], key=lambda edge: edge[2]):
        if components.union(u, v):
            mst.append((u, v, weight))
            total_weight += weight

    if len(mst) < len(vertices) - 1:
        raise ValueError("Граф несвязный: минимального остовного дерева нет")

    return mst, total_weight


if __name__ == "__main__":
    graph = {
        "vertices": ["A", "B", "C", "D", "E"],
        "edges": [
            ("A", "B", 4),
            ("A", "C", 2),
            ("B", "C", 1),
            ("B", "D", 5),
            ("D", "E", 2),
        ],
    }

    mst, total_weight = kruskal(graph)
    print(", ".join(f"{u}{v}={weight}" for u, v, weight in mst))
    print(f"Общий вес: {total_weight}")
