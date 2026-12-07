class AdjacencyListGraph:
    def __init__(self):
        self.adjacency = {}

    def add_vertex(self, vertex):
        if vertex not in self.adjacency:
            self.adjacency[vertex] = []

    def add_edge(self, u, v):
        self.add_vertex(u)
        self.add_vertex(v)
        if self.has_edge(u, v):
            return

        self.adjacency[u].append(v)
        if u != v:
            self.adjacency[v].append(u)

    def has_edge(self, u, v):
        return v in self.adjacency.get(u, ())

    def neighbors(self, vertex):
        return list(self.adjacency.get(vertex, ()))


class AdjacencyMatrixGraph:
    def __init__(self):
        self.indices = {}
        self.matrix = []

    def add_vertex(self, vertex):
        if vertex in self.indices:
            return

        self.indices[vertex] = len(self.matrix)
        for row in self.matrix:
            row.append(0)
        self.matrix.append([0] * len(self.indices))

    def add_edge(self, u, v):
        self.add_vertex(u)
        self.add_vertex(v)
        row, column = self.indices[u], self.indices[v]
        self.matrix[row][column] = 1
        self.matrix[column][row] = 1

    def has_edge(self, u, v):
        row, column = self.indices.get(u), self.indices.get(v)
        return row is not None and column is not None and self.matrix[row][column] == 1

    def neighbors(self, vertex):
        row = self.indices.get(vertex)
        if row is None:
            return []

        return [
            other for other, column in self.indices.items() if self.matrix[row][column]
        ]


def main():
    vertices = ('A', 'B', 'C', 'D', 'E')
    edges = (('A', 'B'), ('A', 'C'), ('B', 'C'), ('B', 'D'), ('C', 'E'))
    list_graph = AdjacencyListGraph()
    matrix_graph = AdjacencyMatrixGraph()

    for graph in (list_graph, matrix_graph):
        for vertex in vertices:
            graph.add_vertex(vertex)
        for u, v in edges:
            graph.add_edge(u, v)

    print('Список смежности')
    for vertex in vertices:
        print(f'{vertex} → {", ".join(list_graph.neighbors(vertex))}')

    print('\nМатрица смежности')
    print('  ' + ' '.join(matrix_graph.indices))
    for vertex, row in zip(matrix_graph.indices, matrix_graph.matrix):
        print(vertex, ' '.join(map(str, row)))

    list_elements = sum(len(row) for row in list_graph.adjacency.values())
    matrix_elements = sum(len(row) for row in matrix_graph.matrix)
    print('\nКоличество элементов для хранения смежности')
    print(f'Список: {list_elements} записей о соседях, по две на ребро.')
    print(f'Матрица: {matrix_elements} ячеек, включая нули.')
    print(f'Матрица хранит в {matrix_elements / list_elements:g} раза больше элементов.')
    print('Каждый способ также хранит по одной записи в словаре на вершину.')


if __name__ == '__main__':
    main()
