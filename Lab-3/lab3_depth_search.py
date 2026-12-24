"""Depth-limited and iterative-deepening search for Lab 3."""

from dataclasses import dataclass
from typing import List, Optional, Tuple

from lab3_search import GRAPH, Graph, _validate_endpoints, format_path


FOUND = "FOUND"
CUTOFF = "CUTOFF"
FAILURE = "FAILURE"


@dataclass
class DepthLimitedResult:
    status: str
    path: Optional[List[str]]
    processed: List[str]


@dataclass
class IterativeDeepeningResult:
    status: str
    path: Optional[List[str]]
    attempts: List[Tuple[int, DepthLimitedResult]]


def depth_limited_search(
    graph: Graph, start: str, goal: str, limit: int
) -> DepthLimitedResult:
    _validate_endpoints(graph, start, goal)
    if limit < 0:
        raise ValueError("depth limit must be nonnegative")

    processed = []

    def visit(node: str, path: List[str], depth: int):
        processed.append(node)
        if node == goal:
            return FOUND, path

        available = [neighbor for neighbor in graph[node] if neighbor not in path]
        if depth == limit:
            return (CUTOFF if available else FAILURE), None

        saw_cutoff = False
        for neighbor in available:
            status, found_path = visit(neighbor, path + [neighbor], depth + 1)
            if status == FOUND:
                return FOUND, found_path
            if status == CUTOFF:
                saw_cutoff = True

        return (CUTOFF if saw_cutoff else FAILURE), None

    status, path = visit(start, [start], 0)
    return DepthLimitedResult(status, path, processed)


def iterative_deepening_search(
    graph: Graph, start: str, goal: str, max_depth: int
) -> IterativeDeepeningResult:
    if max_depth < 0:
        raise ValueError("maximum depth must be nonnegative")

    attempts = []
    for limit in range(max_depth + 1):
        result = depth_limited_search(graph, start, goal, limit)
        attempts.append((limit, result))
        if result.status == FOUND:
            return IterativeDeepeningResult(FOUND, result.path, attempts)
        if result.status == FAILURE:
            return IterativeDeepeningResult(FAILURE, None, attempts)

    return IterativeDeepeningResult(CUTOFF, None, attempts)


def main() -> None:
    print("DLS on the original graph (root A has depth 0)")
    for limit in range(1, 5):
        result = depth_limited_search(GRAPH, "A", "G", limit)
        print(
            "  limit {}: {} | path {} | processed {}".format(
                limit,
                result.status,
                format_path(result.path),
                " -> ".join(result.processed),
            )
        )

    print()
    print("IDDFS (fresh path-local cycle check for every depth)")
    for max_depth in range(1, 5):
        result = iterative_deepening_search(GRAPH, "A", "G", max_depth)
        attempted = []
        for limit, depth_result in result.attempts:
            attempted.append(
                "{}:{} [{}]".format(
                    limit, depth_result.status, " -> ".join(depth_result.processed)
                )
            )
        print(
            "  max depth {}: {} | path {} | attempts {}".format(
                max_depth,
                result.status,
                format_path(result.path),
                "; ".join(attempted),
            )
        )

    cycle_graph = {"A": ["B"], "B": ["A"], "G": []}
    cycle_result = depth_limited_search(cycle_graph, "A", "G", 4)
    print()
    print(
        "Cycle edge case A-B-A, goal G: {} | processed {}".format(
            cycle_result.status, " -> ".join(cycle_result.processed)
        )
    )


if __name__ == "__main__":
    main()
