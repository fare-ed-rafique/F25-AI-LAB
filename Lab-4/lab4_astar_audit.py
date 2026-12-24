"""A* search, heuristic audits, and a controlled UCS comparison for Lab 4."""

import heapq
from dataclasses import dataclass
from itertools import count
from typing import Dict, List, Optional, Tuple


WeightedGraph = Dict[str, List[Tuple[str, int]]]
Heuristic = Dict[str, int]

GRAPH: WeightedGraph = {
    "S": [("A", 1), ("B", 4)],
    "A": [("C", 2)],
    "B": [("G", 5)],
    "C": [("G", 3)],
    "G": [],
}

HEURISTIC: Heuristic = {"S": 5, "A": 4, "B": 4, "C": 2, "G": 0}
OVER_ESTIMATE: Heuristic = {"S": 5, "A": 4, "B": 4, "C": 10, "G": 0}


@dataclass
class SearchResult:
    path: Optional[List[str]]
    cost: Optional[int]
    processed: List[str]
    expanded: List[str]
    trace: List[Tuple[str, int, int, int, List[Tuple[str, int, int, int]]]]


def _validate(
    graph: WeightedGraph, heuristic: Heuristic, start: str, goal: str
) -> None:
    if start not in graph or goal not in graph:
        raise ValueError("start and goal must be present in the graph")
    for node, edges in graph.items():
        if node not in heuristic:
            raise ValueError("missing heuristic value for {!r}".format(node))
        if heuristic[node] < 0:
            raise ValueError("heuristic values must be nonnegative")
        for neighbor, cost in edges:
            if neighbor not in graph:
                raise ValueError("unknown neighbor {!r} from {!r}".format(neighbor, node))
            if cost < 0:
                raise ValueError("A*/UCS requires nonnegative edge costs")


def search(
    graph: WeightedGraph, heuristic: Heuristic, start: str, goal: str
) -> SearchResult:
    """Run graph-search A*; h=0 is UCS. Equal f/g entries follow insertion order."""
    _validate(graph, heuristic, start, goal)
    insertion_order = count()
    frontier = [(heuristic[start], 0, next(insertion_order), start, [start])]
    best_cost = {start: 0}
    processed = []
    expanded = []
    trace = []

    while frontier:
        _, cost, _, node, path = heapq.heappop(frontier)
        if cost != best_cost.get(node):
            continue

        processed.append(node)
        current_f = cost + heuristic[node]
        if node == goal:
            trace.append((node, cost, heuristic[node], current_f, []))
            return SearchResult(path, cost, processed, expanded, trace)

        expanded.append(node)
        for neighbor, edge_cost in graph[node]:
            new_cost = cost + edge_cost
            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                heapq.heappush(
                    frontier,
                    (
                        new_cost + heuristic[neighbor],
                        new_cost,
                        next(insertion_order),
                        neighbor,
                        path + [neighbor],
                    ),
                )

        remaining = sorted(
            (f, g, order, queued_node)
            for f, g, order, queued_node, _ in frontier
            if g == best_cost.get(queued_node)
        )
        trace.append(
            (
                node,
                cost,
                heuristic[node],
                current_f,
                [(queued_node, g, heuristic[queued_node], f)
                 for f, g, _, queued_node in remaining],
            )
        )

    return SearchResult(None, None, processed, expanded, trace)


def independently_sum_path(
    graph: WeightedGraph, path: Optional[List[str]]
) -> Optional[int]:
    if path is None:
        return None
    total = 0
    for source, destination in zip(path, path[1:]):
        matching = [weight for neighbor, weight in graph[source] if neighbor == destination]
        if not matching:
            raise ValueError("path contains an edge absent from the graph")
        total += matching[0]
    return total


def audit_heuristic(
    graph: WeightedGraph, heuristic: Heuristic, goal: str
) -> Tuple[Dict[str, Optional[int]], List[Tuple[str, str, int, int, bool]]]:
    """Return exact remaining costs and per-edge consistency checks."""
    reverse = {node: [] for node in graph}
    for source, edges in graph.items():
        for destination, weight in edges:
            reverse[destination].append((source, weight))

    distances = {node: float("inf") for node in graph}
    distances[goal] = 0
    pending = [(0, goal)]
    while pending:
        distance, node = heapq.heappop(pending)
        if distance != distances[node]:
            continue
        for predecessor, weight in reverse[node]:
            candidate = distance + weight
            if candidate < distances[predecessor]:
                distances[predecessor] = candidate
                heapq.heappush(pending, (candidate, predecessor))

    remaining = {
        node: (int(value) if value != float("inf") else None)
        for node, value in distances.items()
    }
    edge_checks = []
    for source, edges in graph.items():
        for destination, weight in edges:
            rhs = weight + heuristic[destination]
            edge_checks.append(
                (source, destination, heuristic[source], rhs, heuristic[source] <= rhs)
            )
    return remaining, edge_checks


def _format_frontier(frontier):
    if not frontier:
        return "[]"
    return "[{}]".format(
        ", ".join(
            "{}(g={}, h={}, f={})".format(node, g, h, f)
            for node, g, h, f in frontier
        )
    )


def print_run(name: str, heuristic: Heuristic) -> SearchResult:
    result = search(GRAPH, heuristic, "S", "G")
    print("{}:".format(name))
    for node, g, h, f, frontier in result.trace:
        label = "goal processed" if node == "G" else "expanded"
        print(
            "  {} {}: g={}, h={}, f={} | frontier {}".format(
                node, label, g, h, f, _format_frontier(frontier)
            )
        )
    print("  processed: {}".format(" -> ".join(result.processed)))
    print("  expanded (successors examined): {}".format(" -> ".join(result.expanded)))
    print(
        "  result: {} | cost {} | independent sum {}".format(
            " -> ".join(result.path) if result.path else "NOT FOUND",
            result.cost,
            independently_sum_path(GRAPH, result.path),
        )
    )
    print("  expansion count: {}".format(len(result.expanded)))
    return result


def main() -> None:
    print("Graph (travel-time units):")
    for node, edges in GRAPH.items():
        print("  {}: {}".format(node, edges))
    print("Heuristic: {}".format(HEURISTIC))
    print()

    true_remaining, consistency = audit_heuristic(GRAPH, HEURISTIC, "G")
    print("Heuristic audit:")
    print("  true remaining costs: {}".format(true_remaining))
    for source, destination, h_source, rhs, passed in consistency:
        print(
            "  consistency {} -> {}: {} <= {} : {}".format(
                source, destination, h_source, rhs, "PASS" if passed else "FAIL"
            )
        )
    print()

    guided = print_run("A* with supplied heuristic", HEURISTIC)
    print()
    ucs = print_run("UCS control (h=0)", {node: 0 for node in GRAPH})
    print()
    overestimated = print_run("A* with overestimate h(C)=10", OVER_ESTIMATE)
    print()
    print(
        "Comparison: A* cost {}, UCS cost {}; expanded {} vs {}. "
        "Overestimated run cost {} and path {}.".format(
            guided.cost,
            ucs.cost,
            len(guided.expanded),
            len(ucs.expanded),
            overestimated.cost,
            " -> ".join(overestimated.path) if overestimated.path else "NOT FOUND",
        )
    )


if __name__ == "__main__":
    main()
