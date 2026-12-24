"""Uniform-cost search and BFS cost comparison for the weighted Lab 3 graph."""

import heapq
from itertools import count
from typing import Dict, List, Optional, Tuple

from lab3_search import _validate_endpoints, format_path


WeightedGraph = Dict[str, List[Tuple[str, int]]]

# The manual specifies the required route costs, but not every individual edge
# weight. This complete assignment retains all original corridors and adds C-G.
WEIGHTED_GRAPH: WeightedGraph = {
    "A": [("B", 1), ("C", 6)],
    "B": [("D", 2), ("E", 1)],
    "C": [("F", 3), ("G", 6)],
    "D": [],
    "E": [("G", 1)],
    "F": [],
    "G": [],
}


def _validate_weighted_graph(
    graph: WeightedGraph, start: str, goal: str
) -> None:
    _validate_endpoints({node: [] for node in graph}, start, goal)
    for node, edges in graph.items():
        for neighbor, cost in edges:
            if neighbor not in graph:
                raise ValueError(
                    "neighbor {!r} from {!r} is not in the graph".format(
                        neighbor, node
                    )
                )
            if cost < 0:
                raise ValueError("UCS requires nonnegative edge costs")


def uniform_cost_search(
    graph: WeightedGraph, start: str, goal: str
) -> Tuple[Optional[List[str]], Optional[int], List[str]]:
    _validate_weighted_graph(graph, start, goal)
    sequence = count()
    frontier = [(0, next(sequence), start, [start])]
    best_cost = {start: 0}
    processed = []

    while frontier:
        cost, _, node, path = heapq.heappop(frontier)
        if cost != best_cost.get(node):
            continue
        processed.append(node)
        if node == goal:
            return path, cost, processed

        for neighbor, edge_cost in graph[node]:
            new_cost = cost + edge_cost
            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                heapq.heappush(
                    frontier,
                    (new_cost, next(sequence), neighbor, path + [neighbor]),
                )

    return None, None, processed


def breadth_first_path(graph: WeightedGraph, start: str, goal: str):
    _validate_weighted_graph(graph, start, goal)
    frontier = [(start, [start])]
    discovered = {start}

    while frontier:
        node, path = frontier.pop(0)
        if node == goal:
            return path
        for neighbor, _ in graph[node]:
            if neighbor not in discovered:
                discovered.add(neighbor)
                frontier.append((neighbor, path + [neighbor]))
    return None


def path_cost(graph: WeightedGraph, path: Optional[List[str]]) -> Optional[int]:
    if path is None:
        return None
    total = 0
    for source, destination in zip(path, path[1:]):
        edge_costs = [cost for neighbor, cost in graph[source] if neighbor == destination]
        if not edge_costs:
            raise ValueError("path contains a missing edge")
        total += edge_costs[0]
    return total


def main() -> None:
    print("Weighted edges (all costs are nonnegative):")
    for node, edges in WEIGHTED_GRAPH.items():
        for neighbor, cost in edges:
            print("  {} -> {}: {}".format(node, neighbor, cost))

    bfs_path = breadth_first_path(WEIGHTED_GRAPH, "A", "G")
    bfs_cost = path_cost(WEIGHTED_GRAPH, bfs_path)
    ucs_path, ucs_cost, processed = uniform_cost_search(
        WEIGHTED_GRAPH, "A", "G"
    )
    independently_summed_cost = path_cost(WEIGHTED_GRAPH, ucs_path)

    print()
    print(
        "BFS: path {} | hops {} | total cost {}".format(
            format_path(bfs_path), len(bfs_path) - 1, bfs_cost
        )
    )
    print(
        "UCS: path {} | hops {} | total cost {}".format(
            format_path(ucs_path),
            len(ucs_path) - 1 if ucs_path else "N/A",
            ucs_cost,
        )
    )
    print("UCS processing order: {}".format(" -> ".join(processed)))
    print("Independent UCS path-cost sum: {}".format(independently_summed_cost))
    print(
        "Interpretation: BFS minimizes hops; UCS minimizes accumulated travel cost."
    )


if __name__ == "__main__":
    main()
