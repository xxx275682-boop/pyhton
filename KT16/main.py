from collections import deque


def topological_sort(graph):
    # возвращает топологический порядок или вызывает ValueError при цикле
    in_degree = dict.fromkeys(graph, 0)
    for neighbors in graph.values():
        for neighbor in neighbors:
            in_degree[neighbor] = in_degree.get(neighbor, 0) + 1

    ready = deque(vertex for vertex, degree in in_degree.items() if degree == 0)
    order = []

    while ready:
        vertex = ready.popleft()
        order.append(vertex)

        for neighbor in graph.get(vertex, ()):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                ready.append(neighbor)

    if len(order) != len(in_degree):
        raise ValueError("Граф содержит цикл")

    return order


if __name__ == "__main__":
    graph = {
        "A": ["C"],
        "B": ["C", "D"],
        "C": ["E"],
        "D": ["E"],
        "E": ["F"],
        "F": [],
    }

    print(" → ".join(topological_sort(graph)))

    graph["F"].append("B")
    try:
        print(" → ".join(topological_sort(graph)))
    except ValueError as error:
        print(f"После добавления ребра F → B: {error}")
