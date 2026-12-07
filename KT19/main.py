from heapq import heappop, heappush
from itertools import count


def prim(graph, start):
    if start not in graph:
        raise ValueError("Стартовая вершина отсутствует в графе")

    visited = {start}
    edges = []
    total_weight = 0
    queue = []
    # При равных весах сравниваем порядок добавления, а не имена вершин.
    order = count()

    for neighbor, weight in graph[start]:
        if neighbor not in visited:
            heappush(queue, (weight, next(order), start, neighbor))

    while queue and len(visited) < len(graph):
        weight, _, source, target = heappop(queue)
        if target in visited:
            continue

        visited.add(target)
        edges.append((source, target, weight))
        total_weight += weight

        for neighbor, next_weight in graph[target]:
            if neighbor not in visited:
                heappush(queue, (next_weight, next(order), target, neighbor))

    if len(visited) != len(graph):
        raise ValueError("Граф несвязный")

    return edges, total_weight


if __name__ == "__main__":
    graph = {
        "A": [("B", 4), ("C", 2)],
        "B": [("A", 4), ("C", 1), ("D", 5)],
        "C": [("A", 2), ("B", 1), ("D", 8)],
        "D": [("B", 5), ("C", 8), ("E", 2)],
        "E": [("D", 2)],
    }

    edges, total_weight = prim(graph, "A")
    print(", ".join(f"{source}{target}={weight}" for source, target, weight in edges))
    print(f"Итоговый вес: {total_weight}, количество рёбер: {len(edges)}")
