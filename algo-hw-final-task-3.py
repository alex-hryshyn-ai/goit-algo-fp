import heapq
import sys


def dijkstra_with_heap(graph: dict, start):
    """
    Дейкстра з бінарною купою (priority queue).

    Повертає:
    - distances: найкоротші відстані від start до всіх вершин
    - previous: попередник для відновлення шляху (за потреби)
    """
    if start not in graph:
        raise KeyError(f"Start vertex {start!r} is not in graph")

    distances = {vertex: float("infinity") for vertex in graph}
    previous = {vertex: None for vertex in graph}
    distances[start] = 0

    heap = [(0, start)]  # (distance, vertex)

    while heap:
        current_distance, u = heapq.heappop(heap)

        # "Ледачі" записи: якщо це неактуальна відстань — пропускаємо
        if current_distance != distances[u]:
            continue

        for v, weight in graph[u].items():
            if weight < 0:
                raise ValueError("Dijkstra's algorithm requires non-negative edge weights")

            new_distance = current_distance + weight
            if new_distance < distances[v]:
                distances[v] = new_distance
                previous[v] = u
                heapq.heappush(heap, (new_distance, v))

    return distances, previous


def reconstruct_path(previous: dict, start, end):
    """Відновлює шлях start -> end за словником previous (якщо шлях існує)."""
    if start == end:
        return [start]

    path = []
    cur = end
    while cur is not None:
        path.append(cur)
        if cur == start:
            break
        cur = previous[cur]

    if not path or path[-1] != start:
        return None

    path.reverse()
    return path


def create_weighted_graph():
    users = ["Olena", "Andriy", "Kateryna", "Dmytro", "Iryna", "Vasyl"]
    friendships = [
        ("Olena", "Andriy", 5),
        ("Olena", "Kateryna", 3),
        ("Olena", "Dmytro", 2),
        ("Andriy", "Kateryna", 4),
        ("Andriy", "Iryna", 6),
        ("Kateryna", "Vasyl", 7),
        ("Dmytro", "Iryna", 3),
        ("Iryna", "Vasyl", 2),
    ]

    graph = {u: {} for u in users}
    for a, b, w in friendships:
        graph[a][b] = w
        graph[b][a] = w
    return graph


def main():
    graph = create_weighted_graph()
    start = sys.argv[1] if len(sys.argv) > 1 else "Olena"

    distances, previous = dijkstra_with_heap(graph, start)

    print(f"--- Shortest paths from {start} (Dijkstra + binary heap) ---")
    for v in graph:
        if v == start:
            continue
        d = distances[v]
        if d == float("infinity"):
            print(f"To {v}: No path exists")
        else:
            path = reconstruct_path(previous, start, v)
            print(f"To {v}: distance = {d}, path = {path}")


if __name__ == "__main__":
    main()


