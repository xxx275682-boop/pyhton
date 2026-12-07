def minimum_spanning_tree(graph):
    # возвращает рёбра остова и его вес для списка (вершина, вершина, вес)."""
    edges = sorted(graph, key=lambda edge: edge[2])
    parent = {vertex: vertex for start, end, _ in edges for vertex in (start, end)}
    size = dict.fromkeys(parent, 1)

    def find(vertex):
        while parent[vertex] != vertex:
            parent[vertex] = parent[parent[vertex]]
            vertex = parent[vertex]
        return vertex

    tree = []
    total_weight = 0
    for start, end, weight in edges:
        start_root = find(start)
        end_root = find(end)
        if start_root == end_root:
            continue

        if size[start_root] < size[end_root]:
            start_root, end_root = end_root, start_root
        parent[end_root] = start_root
        size[start_root] += size[end_root]
        tree.append((start, end, weight))
        total_weight += weight
        if len(tree) == len(parent) - 1:
            break

    if parent and len(tree) != len(parent) - 1:
        raise ValueError("Граф несвязный, остовного дерева нет.")

    return tree, total_weight


if __name__ == "__main__":
    graph = [
        ("A", "B", 4),
        ("A", "C", 2),
        ("B", "C", 1),
        ("B", "D", 5),
        ("C", "D", 8),
        ("C", "E", 10),
        ("D", "E", 2),
        ("B", "E", 6),
    ]

    tree, total_weight = minimum_spanning_tree(graph)
    print("Выбранные рёбра:", ", ".join(f"{start}{end}={weight}" for start, end, weight in tree))
    print("Общий вес дерева:", total_weight)
    print("Число рёбер:", len(tree))
    print(
        "Предотвращение циклов: система непересекающихся множеств (Union-Find) "
        "пропускает ребро, если его концы уже в одной компоненте."
    )
