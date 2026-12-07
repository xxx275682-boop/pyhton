from collections import deque
from math import inf
from numbers import Real


CAMPUS_VERTICES = {
    "A": "Административный корпус",
    "B": "Библиотека",
    "C": "Учебный корпус",
    "D": "Лаборатория",
    "E": "Общежитие",
    "F": "Спортивный комплекс",
    "G": "Автостоянка",
}

CAMPUS_EDGES = (
    ("A", "B", 3),
    ("A", "C", 8),
    ("A", "E", 15),
    ("B", "C", 2),
    ("B", "D", 5),
    ("C", "D", 1),
    ("C", "E", 7),
    ("D", "B", 4),
    ("D", "E", 2),
    ("D", "F", 6),
    ("E", "F", 1),
    ("F", "C", 3),
    ("G", "F", 2),
)


class DirectedWeightedGraph:
    def __init__(self, *, allow_nonpositive_weights=False):
        self.vertices = []
        self.adjacency = {}
        self.allow_nonpositive_weights = allow_nonpositive_weights

    def add_vertex(self, vertex):
        if vertex in self.adjacency:
            return False
        self.vertices.append(vertex)
        self.adjacency[vertex] = {}
        return True

    def add_edge(self, source, target, weight):
        if source not in self.adjacency or target not in self.adjacency:
            return False
        if source == target or self.has_edge(source, target):
            return False
        if isinstance(weight, bool) or not isinstance(weight, Real):
            return False
        if not -inf < weight < inf:
            return False
        if weight <= 0 and not self.allow_nonpositive_weights:
            return False

        self.adjacency[source][target] = weight
        return True

    def remove_edge(self, source, target):
        if not self.has_edge(source, target):
            return False
        del self.adjacency[source][target]
        return True

    def remove_vertex(self, vertex):
        if vertex not in self.adjacency:
            return False
        self.vertices.remove(vertex)
        del self.adjacency[vertex]
        for edges in self.adjacency.values():
            edges.pop(vertex, None)
        return True

    def has_edge(self, source, target):
        return target in self.adjacency.get(source, {})

    def get_weight(self, source, target):
        return self.adjacency.get(source, {}).get(target)

    def neighbors(self, vertex):
        return sorted(self.adjacency[vertex])

    def in_neighbors(self, vertex):
        if vertex not in self.adjacency:
            raise KeyError(vertex)
        return sorted(source for source in self.vertices if self.has_edge(source, vertex))

    def in_degree(self, vertex):
        return len(self.in_neighbors(vertex))

    def out_degree(self, vertex):
        return len(self.adjacency[vertex])

    def vertex_count(self):
        return len(self.vertices)

    def edge_count(self):
        return sum(len(edges) for edges in self.adjacency.values())


def build_campus_graph():
    graph = DirectedWeightedGraph()
    for vertex in CAMPUS_VERTICES:
        graph.add_vertex(vertex)
    for source, target, weight in CAMPUS_EDGES:
        graph.add_edge(source, target, weight)
    return graph


def to_edge_list(graph):
    return [
        (source, target, weight)
        for source, edges in to_adjacency_list(graph).items()
        for target, weight in edges
    ]


def to_adjacency_list(graph):
    return {
        source: [
            (target, graph.get_weight(source, target))
            for target in graph.neighbors(source)
        ]
        for source in graph.vertices
    }


def to_adjacency_matrix(graph):
    return [
        [int(graph.has_edge(source, target)) for target in graph.vertices]
        for source in graph.vertices
    ]


def to_weight_matrix(graph):
    matrix = []
    for source in graph.vertices:
        row = []
        for target in graph.vertices:
            weight = graph.get_weight(source, target)
            if source == target:
                row.append(0)
            elif weight is None:
                row.append(inf)
            else:
                row.append(weight)
        matrix.append(row)
    return matrix


def has_directed_cycle(graph):
    # При топологической сортировке вершины цикла останутся необработанными.
    in_degrees = dict.fromkeys(graph.vertices, 0)
    for source in graph.vertices:
        for target in graph.neighbors(source):
            in_degrees[target] += 1
    queue = deque(vertex for vertex in graph.vertices if in_degrees[vertex] == 0)
    visited_count = 0

    while queue:
        source = queue.popleft()
        visited_count += 1
        for target in graph.neighbors(source):
            in_degrees[target] -= 1
            if in_degrees[target] == 0:
                queue.append(target)
    return visited_count < graph.vertex_count()


def reachable_vertices(start, adjacency):
    visited = {start}
    queue = deque([start])
    while queue:
        for neighbor in adjacency[queue.popleft()]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return visited


def is_weakly_connected(graph):
    if not graph.vertices:
        return True
    undirected = {
        vertex: sorted(set(graph.neighbors(vertex)) | set(graph.in_neighbors(vertex)))
        for vertex in graph.vertices
    }
    return len(reachable_vertices(graph.vertices[0], undirected)) == graph.vertex_count()


def is_strongly_connected(graph):
    if not graph.vertices:
        return True
    start = graph.vertices[0]
    outgoing = {vertex: graph.neighbors(vertex) for vertex in graph.vertices}
    incoming = {vertex: graph.in_neighbors(vertex) for vertex in graph.vertices}
    return (
        len(reachable_vertices(start, outgoing))
        == len(reachable_vertices(start, incoming))
        == graph.vertex_count()
    )


def is_valid_walk(graph, vertices):
    return (
        bool(vertices)
        and all(vertex in graph.adjacency for vertex in vertices)
        and all(
            graph.has_edge(source, target)
            for source, target in zip(vertices, vertices[1:])
        )
    )


def walk_weight(graph, vertices):
    """Вернуть вес маршрута или None для недопустимой последовательности."""
    if not is_valid_walk(graph, vertices):
        return None
    return sum(
        graph.get_weight(source, target)
        for source, target in zip(vertices, vertices[1:])
    )


def is_simple_path(vertices):
    """Проверить неповторяемость вершин. Наличие рёбер проверяет is_valid_walk."""
    return bool(vertices) and len(vertices) == len(set(vertices))


def is_cycle(graph, vertices):
    return (
        len(vertices) >= 3
        and vertices[0] == vertices[-1]
        and is_simple_path(vertices[:-1])
        and is_valid_walk(graph, vertices)
    )


def floyd_warshall(graph):
    """Вернуть матрицу кратчайших расстояний в порядке graph.vertices."""
    distances = to_weight_matrix(graph)
    size = graph.vertex_count()
    for intermediate in range(size):
        for source in range(size):
            first_leg = distances[source][intermediate]
            if first_leg == inf:
                continue
            for target in range(size):
                second_leg = distances[intermediate][target]
                if second_leg == inf:
                    continue
                candidate = first_leg + second_leg
                if candidate < distances[source][target]:
                    distances[source][target] = candidate

    if any(distances[index][index] < 0 for index in range(size)):
        raise ValueError("Граф содержит цикл отрицательного веса")
    return distances


def yes_no(condition):
    return "да" if condition else "нет"


def print_matrix(vertices, matrix):
    print("  " + " ".join(f"{vertex:>4}" for vertex in vertices))
    for vertex, row in zip(vertices, matrix):
        values = ("∞" if value == inf else str(value) for value in row)
        print(f"{vertex} " + " ".join(f"{value:>4}" for value in values))


def main():
    graph = build_campus_graph()

    print("1. Основные понятия графов")
    print(f"Вершин: {graph.vertex_count()}, рёбер: {graph.edge_count()}")
    for vertex, name in CAMPUS_VERTICES.items():
        print(f"{vertex} — {name}")

    edges = to_edge_list(graph)
    pairs = [(source, target) for source, target, _ in edges]
    print("Ориентированный: да")
    print("Взвешенный: да")
    print(f"Петли: {yes_no(any(source == target for source, target in pairs))}")
    print(f"Кратные рёбра: {yes_no(len(set(pairs)) < len(pairs))}")
    print(f"Циклы: {yes_no(has_directed_cycle(graph))}")
    print(f"Слабосвязный: {yes_no(is_weakly_connected(graph))}")
    print(f"Сильносвязный: {yes_no(is_strongly_connected(graph))}")

    print("\n2. Проверка операций")
    print(f"Повторное добавление A → B: {yes_no(graph.add_edge('A', 'B', 3))}")
    print(f"Добавление петли A → A: {yes_no(graph.add_edge('A', 'A', 1))}")
    print(f"Добавление ребра X → A: {yes_no(graph.add_edge('X', 'A', 1))}")
    print(f"Удаление A → E: {yes_no(graph.remove_edge('A', 'E'))}")
    print(f"Рёбер после удаления: {graph.edge_count()}")
    print(f"Восстановление A → E: {yes_no(graph.add_edge('A', 'E', 15))}")
    print(f"Рёбер после восстановления: {graph.edge_count()}")

    print("\n3. Представления графа")
    print("Список рёбер")
    print(to_edge_list(graph))
    print("Список смежности")
    for vertex, edges in to_adjacency_list(graph).items():
        neighbors = ", ".join(f"{target}({weight})" for target, weight in edges)
        print(f"{vertex}: {neighbors}")
    print("Матрица смежности")
    print_matrix(graph.vertices, to_adjacency_matrix(graph))
    print("Начальная матрица весов")
    print_matrix(graph.vertices, to_weight_matrix(graph))

    print("\n4. Степени вершин и характеристики графа")
    print("Вершина  Исх. степень  Вх. степень  Исходящие  Входящие")
    for vertex in graph.vertices:
        outgoing = ", ".join(graph.neighbors(vertex)) or "—"
        incoming = ", ".join(graph.in_neighbors(vertex)) or "—"
        print(
            f"{vertex:^7}  {graph.out_degree(vertex):^12}  {graph.in_degree(vertex):^11}"
            f"  {outgoing:<9}  {incoming}"
        )
    outgoing_sum = sum(graph.out_degree(vertex) for vertex in graph.vertices)
    incoming_sum = sum(graph.in_degree(vertex) for vertex in graph.vertices)
    print(f"Сумма исходящих степеней: {outgoing_sum}")
    print(f"Сумма входящих степеней: {incoming_sum}")
    degrees_match = outgoing_sum == incoming_sum == graph.edge_count()
    print(f"Обе суммы равны числу рёбер: {yes_no(degrees_match)}")
    sources = [vertex for vertex in graph.vertices if graph.in_degree(vertex) == 0]
    sinks = [vertex for vertex in graph.vertices if graph.out_degree(vertex) == 0]
    print(f"Источники: {', '.join(sources) or 'нет'}")
    print(f"Стоки: {', '.join(sinks) or 'нет'}")

    print("\n5. Маршруты, пути и циклы")
    routes = ("ABCDEF", "BCDB", "ADE", "ABCB")
    for route in routes:
        print(" → ".join(route))
        if is_valid_walk(graph, route):
            print("  Допустимый маршрут: да")
            print(f"  Простой путь: {yes_no(is_simple_path(route))}")
            print(f"  Цикл: {yes_no(is_cycle(graph, route))}")
            print(f"  Число рёбер: {len(route) - 1}")
            print(f"  Вес: {walk_weight(graph, route)} мин.")
        else:
            for source, target in zip(route, route[1:]):
                if not graph.has_edge(source, target):
                    print(f"  Недопустимый маршрут: отсутствует ребро {source} → {target}")
                    break

    print("\nМатрица кратчайших расстояний по алгоритму Флойда — Уоршелла")
    print_matrix(graph.vertices, floyd_warshall(graph))


if __name__ == "__main__":
    main()
