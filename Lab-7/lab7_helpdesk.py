"""Rule-based campus helpdesk routing with breadth-first search."""

import argparse
import re
from collections import deque
from dataclasses import dataclass


START = "Helpdesk"
SUPPORT_GRAPH = {
    "Helpdesk": ("Student Services", "IT Support", "Library"),
    "Student Services": ("Helpdesk", "Registrar", "Financial Aid"),
    "IT Support": ("Helpdesk", "Library"),
    "Library": ("Helpdesk", "IT Support"),
    "Registrar": ("Student Services",),
    "Financial Aid": ("Student Services",),
}

KEYWORD_RULES = (
    (
        "Registrar",
        frozenset(
            {"registration", "register", "enrol", "enroll", "enrollment", "course"}
        ),
        "Ask the Registrar about registration and course records.",
    ),
    (
        "Financial Aid",
        frozenset(
            {
                "tuition",
                "fee",
                "fees",
                "payment",
                "scholarship",
                "grant",
                "loan",
                "financial",
                "aid",
            }
        ),
        "Ask Financial Aid about tuition, fees, scholarships, or payment options.",
    ),
    (
        "IT Support",
        frozenset(
            {
                "password",
                "login",
                "log",
                "wifi",
                "internet",
                "email",
                "computer",
                "account",
                "locked",
                "network",
            }
        ),
        "Ask IT Support for account, network, or computer assistance.",
    ),
    (
        "Library",
        frozenset({"library", "book", "books", "borrow", "study", "database"}),
        "Ask the Library about books, study spaces, or research resources.",
    ),
    (
        "Student Services",
        frozenset({"card", "id", "counseling", "counselling", "housing", "residence"}),
        "Ask Student Services about student cards and general campus services.",
    ),
)

TOKEN_PATTERN = re.compile(r"[^\W_]+", flags=re.UNICODE)
UNKNOWN_RESPONSE = (
    "I couldn't match that query to a support topic. Please rephrase it or contact "
    "the campus helpdesk for direction."
)
LIMITATION_NOTICE = (
    "This simple assistant provides routing guidance only, not authoritative "
    "university advice."
)


@dataclass(frozen=True)
class HelpdeskResult:
    query: str
    tokens: tuple[str, ...]
    destination: str | None
    path: tuple[str, ...]
    expanded: tuple[str, ...]
    response: str


def tokenize(query: str) -> tuple[str, ...]:
    """Lowercase the query and retain Unicode letter/number word sequences."""
    return tuple(TOKEN_PATTERN.findall(query.casefold()))


def breadth_first_search(graph, start: str, goal: str):
    """Return a shortest unweighted path and the order nodes were expanded."""
    if start not in graph or goal not in graph:
        raise ValueError("start and goal must be graph locations")
    for neighbors in graph.values():
        if any(neighbor not in graph for neighbor in neighbors):
            raise ValueError("graph contains an edge to an unknown location")

    queue = deque([start])
    parents = {start: None}
    expanded = []
    while queue:
        current = queue.popleft()
        expanded.append(current)
        if current == goal:
            path = []
            node = goal
            while node is not None:
                path.append(node)
                node = parents[node]
            return tuple(reversed(path)), tuple(expanded)
        for neighbor in graph[current]:
            if neighbor not in parents:
                parents[neighbor] = current
                queue.append(neighbor)
    return None, tuple(expanded)


def analyze_query(query: str, graph=SUPPORT_GRAPH) -> HelpdeskResult:
    tokens = tokenize(query)
    token_set = set(tokens)
    for destination, keywords, response in KEYWORD_RULES:
        if token_set.intersection(keywords):
            path, expanded = breadth_first_search(graph, START, destination)
            if path is None:
                raise ValueError("no route from the helpdesk to " + destination)
            return HelpdeskResult(
                query, tokens, destination, path, expanded, response
            )
    return HelpdeskResult(query, tokens, None, (), (), UNKNOWN_RESPONSE)


def print_result(result: HelpdeskResult) -> None:
    print("Query:", result.query)
    print("Clean tokens:", list(result.tokens))
    if result.destination is None:
        print("Matched service: none")
        print("BFS expansion: not run")
        print("Route: unavailable")
    else:
        print("Matched service:", result.destination)
        print("BFS expansion:", " -> ".join(result.expanded))
        print("Route:", " -> ".join(result.path))
    print("Guidance:", result.response)
    print("Limit:", LIMITATION_NOTICE)
    print()


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "query",
        nargs="*",
        help="student question; omit it to use interactive mode",
    )
    args = parser.parse_args(argv)
    if args.query:
        print_result(analyze_query(" ".join(args.query)))
        return

    print("Campus Helpdesk Assistant. Type exit to stop.")
    while True:
        try:
            query = input("Query: ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if query.strip().casefold() == "exit":
            return
        print_result(analyze_query(query))


if __name__ == "__main__":
    main()
