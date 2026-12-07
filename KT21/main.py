from math import inf


def bellman_ford(graph, start):
    distances = dict.fromkeys(graph, inf)
    edges = []
    for source, neighbors in graph.items():
        for target, weight in neighbors.items():
            distances.setdefault(target, inf)
            edges.append((source, target, weight))

    if start not in distances:
        raise ValueError(f"Стартовая вершина {start!r} отсутствует в графе")

    predecessors = dict.fromkeys(distances)
    distances[start] = 0

    for _ in range(len(distances) - 1):
        updated = False
        for source, target, weight in edges:
            candidate = distances[source] + weight
            if candidate < distances[target]:
                distances[target] = candidate
                predecessors[target] = source
                updated = True
        if not updated:
            break

    has_negative_cycle = any(
        distances[source] + weight < distances[target]
        for source, target, weight in edges
    )
    return distances, predecessors, has_negative_cycle


if __name__ == "__main__":
    graph = {
        "A": {"B": 4, "C": 5},
        "B": {"C": -2, "D": 6},
        "C": {"D": 3, "E": 4},
        "D": {"E": 2},
        "E": {},
    }

    distances, predecessors, has_negative_cycle = bellman_ford(graph, "A")
    print("Расстояния:", distances)
    print("Предки:", predecessors)
    print("Отрицательный цикл:", has_negative_cycle)

    graph["E"]["B"] = -7
    _, _, has_negative_cycle = bellman_ford(graph, "A")
    print("Отрицательный цикл после добавления E → B:", has_negative_cycle)
