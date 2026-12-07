from collections import deque


def breadth_first_search(adjacency, start):
    queue = deque([start])
    parents = {start: None}

    while queue:
        vertex = queue.popleft()
        for neighbor in adjacency[vertex]:
            if neighbor not in parents:
                parents[neighbor] = vertex
                queue.append(neighbor)

    return parents


def main():
    vertices = ["A", "B", "C", "D", "E"]
    edges = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("C", "E")]

    adjacency = {vertex: [] for vertex in vertices}
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)

    print("2.Порядок и размер графа")
    print(f"Порядок — {len(vertices)} вершин. Размер — {len(edges)} рёбер.")

    print("\n3.Степени вершин")
    for vertex, neighbors in adjacency.items():
        print(f"deg({vertex}) = {len(neighbors)}")

    print("\n4.Примеры")
    print("Маршрут A → B → A → C (вершина A и ребро AB повторяются).")
    print("Простой путь D → B → C → E (все вершины различны).")
    print("Цикл A → B → C → A (начало и конец совпадают).")

    print("\n5.Список смежности")
    for vertex, neighbors in adjacency.items():
        print(f"{vertex} — {', '.join(neighbors)}")

    # Поиск в ширину посещает вершины в порядке возрастания расстояния от A.
    parents = breadth_first_search(adjacency, "A")

    print("\n6.Связность графа")
    if len(parents) == len(vertices):
        print("Граф связный, так как из A достижимы все вершины.")
    else:
        print("Граф несвязный, так как из A достижимы только некоторые вершины.")

    print("\n7.Кратчайший путь из A в E")
    if "E" in parents:
        path = []
        vertex = "E"
        while vertex is not None:
            path.append(vertex)
            vertex = parents[vertex]
        path.reverse()
        print(" → ".join(path))
        print(f"Длина пути в рёбрах — {len(path) - 1}.")
    else:
        print("Пути из A в E нет.")


if __name__ == "__main__":
    main()
