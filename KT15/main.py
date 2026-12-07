from collections import deque


def bfs(graph, start):
    queue = deque([start])
    visited = {start}
    order = []

    while queue:
        vertex = queue.popleft()
        order.append(vertex)

        for neighbor in graph.get(vertex, ()):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

    return order


def dfs(graph, start):
    stack = [start]
    visited = set()
    order = []

    while stack:
        vertex = stack.pop()
        if vertex in visited:
            continue

        visited.add(vertex)
        order.append(vertex)

        # Последний добавленный сосед извлекается первым.
        stack.extend(reversed(graph.get(vertex, ())))

    return order


if __name__ == "__main__":
    graph = {
        "A": ["B", "C"],
        "B": ["A", "C", "D"],
        "C": ["A", "B", "E"],
        "D": ["B"],
        "E": ["C"],
    }

    print("BFS:", " → ".join(bfs(graph, "A")))
    print("DFS:", " → ".join(dfs(graph, "A")))
