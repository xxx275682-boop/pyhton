from math import inf


def floyd_warshall(graph):
    vertices = dict.fromkeys(graph)
    for edges in graph.values():
        vertices.update(dict.fromkeys(edges))

    distances = {start: dict.fromkeys(vertices, inf) for start in vertices}
    next_vertex = {start: dict.fromkeys(vertices) for start in vertices}

    for start in vertices:
        distances[start][start] = 0
        next_vertex[start][start] = start
        for end, weight in graph.get(start, {}).items():
            if weight < distances[start][end]:
                distances[start][end] = weight
                next_vertex[start][end] = end

    for via in vertices:
        for start in vertices:
            if distances[start][via] == inf:
                continue
            for end in vertices:
                candidate = distances[start][via] + distances[via][end]
                if candidate < distances[start][end]:
                    distances[start][end] = candidate
                    next_vertex[start][end] = next_vertex[start][via]

    has_negative_cycle = any(distances[v][v] < 0 for v in vertices)
    return distances, next_vertex, has_negative_cycle


def restore_path(start, end, distances, next_vertex):
    if distances[start][end] == inf:
        return None

    for via in distances:
        if (
            distances[via][via] < 0
            and distances[start][via] != inf
            and distances[via][end] != inf
        ):
            raise ValueError("Кратчайший маршрут не определён из-за отрицательного цикла")

    path = [start]
    while start != end:
        start = next_vertex[start][end]
        path.append(start)
    return path


if __name__ == "__main__":
    graph = {
        "A": {"B": 2},
        "B": {"C": 2},
        "C": {"D": -1, "E": 2},
        "D": {},
        "E": {},
    }

    distances, next_vertex, _ = floyd_warshall(graph)
    for start, end in [("A", "E"), ("B", "D"), ("E", "A")]:
        path = restore_path(start, end, distances, next_vertex)
        if path is None:
            print(f"{start}→{end}: пути нет")
        else:
            print(f"{start}→{end}: {'→'.join(path)}, вес {distances[start][end]}")

    graph["E"]["B"] = -7
    _, _, has_negative_cycle = floyd_warshall(graph)
    if has_negative_cycle:
        print("После добавления E→B=-7 обнаружен отрицательный цикл")
