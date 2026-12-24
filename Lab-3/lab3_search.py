"""Breadth-first and depth-first search for the Lab 3 A-G graph."""

from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


Graph = Dict[str, List[str]]

GRAPH: Graph = {
    "A": ["B", "C"],
    "B": ["D", "E"],
    "C": ["F"],
    "D": [],
    "E": ["G"],
    "F": [],
    "G": [],
}


@dataclass
class SearchResult:
    path: Optional[List[str]]
    processed: List[str]


def _validate_endpoints(graph: Graph, start: str, goal: str) -> None:
    if start not in graph:
        raise ValueError("start state is not in the graph: {!r}".format(start))
    if goal not in graph:
        raise ValueError("goal state is not in the graph: {!r}".format(goal))


def breadth_first_search(graph: Graph, start: str, goal: str) -> SearchResult:
    _validate_endpoints(graph, start, goal)
    frontier = deque([(start, [start])])
    discovered = {start}
    processed = []

    while frontier:
        node, path = frontier.popleft()
        processed.append(node)
        if node == goal:
            return SearchResult(path, processed)

        for neighbor in graph[node]:
            if neighbor not in discovered:
                discovered.add(neighbor)
                frontier.append((neighbor, path + [neighbor]))

    return SearchResult(None, processed)


def depth_first_search(graph: Graph, start: str, goal: str) -> SearchResult:
    _validate_endpoints(graph, start, goal)
    frontier = [(start, [start])]
    processed_set = set()
    processed = []

    while frontier:
        node, path = frontier.pop()
        if node in processed_set:
            continue
        processed_set.add(node)
        processed.append(node)
        if node == goal:
            return SearchResult(path, processed)

        # Reverse insertion makes the first listed successor the next popped.
        for neighbor in reversed(graph[node]):
            if neighbor not in processed_set:
                frontier.append((neighbor, path + [neighbor]))

    return SearchResult(None, processed)


def format_path(path: Optional[List[str]]) -> str:
    return " -> ".join(path) if path else "NOT FOUND"


def print_trace(
    algorithm: str,
    graph: Graph,
    start: str,
    goal: str,
    use_stack: bool = False,
) -> SearchResult:
    _validate_endpoints(graph, start, goal)
    frontier = [(start, [start])]
    discovered = {start} if not use_stack else set()
    processed_set = set()
    processed = []
    print("{} trace (frontier shown next to be processed first):".format(algorithm))

    while frontier:
        display = [item[0] for item in (list(reversed(frontier)) if use_stack else frontier)]
        node, path = frontier.pop() if use_stack else frontier.pop(0)
        if use_stack and node in processed_set:
            continue
        if use_stack:
            processed_set.add(node)
        processed.append(node)

        if node == goal:
            print("  process {} | frontier {}".format(node, display[1:]))
            print("  path: {}".format(format_path(path)))
            print("  processed: {}".format(" -> ".join(processed)))
            return SearchResult(path, processed)

        for neighbor in (reversed(graph[node]) if use_stack else graph[node]):
            if use_stack:
                if neighbor not in processed_set:
                    frontier.append((neighbor, path + [neighbor]))
            elif neighbor not in discovered:
                discovered.add(neighbor)
                frontier.append((neighbor, path + [neighbor]))
        next_frontier = [
            item[0] for item in (list(reversed(frontier)) if use_stack else frontier)
        ]
        print("  process {} | frontier {}".format(node, next_frontier))

    print("  path: NOT FOUND")
    print("  processed: {}".format(" -> ".join(processed)))
    return SearchResult(None, processed)


def main() -> None:
    bfs = print_trace("BFS", GRAPH, "A", "G")
    print()
    dfs = print_trace("DFS", GRAPH, "A", "G", use_stack=True)
    print()
    print("Summary")
    print("  BFS path: {}".format(format_path(bfs.path)))
    print("  DFS path: {}".format(format_path(dfs.path)))
    print("  BFS processed: {}".format(" -> ".join(bfs.processed)))
    print("  DFS processed: {}".format(" -> ".join(dfs.processed)))
    print("  DFS pushes successors in reverse order so the first listed is popped first.")


if __name__ == "__main__":
    main()
