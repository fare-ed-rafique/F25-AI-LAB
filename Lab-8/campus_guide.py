"""Student Campus Guide using keyword rules and breadth-first search."""

import argparse
import re
import unicodedata
from collections import deque


START = "Helpdesk"
CAMPUS_MAP = {
    "Helpdesk": ("Student Center", "Library"),
    "Student Center": ("Helpdesk", "Registrar", "Finance Office", "IT Office"),
    "Registrar": ("Student Center",),
    "Library": ("Helpdesk", "IT Office"),
    "IT Office": ("Student Center", "Library"),
    "Finance Office": ("Student Center",),
}

SERVICES = {
    "Registration": {
        "keywords": {"registration", "register", "enroll", "enrollment", "course"},
        "location": "Registrar",
        "response": "The Registrar handles registration and course-record questions.",
    },
    "Library": {
        "keywords": {"library", "book", "books", "borrow", "study", "database"},
        "location": "Library",
        "response": "The Library can help with books, study spaces, and research resources.",
    },
    "Technology": {
        "keywords": {"password", "login", "wifi", "internet", "email", "computer"},
        "location": "IT Office",
        "response": "The IT Office can help with accounts, devices, and campus network access.",
    },
    "Finance": {
        "keywords": {"tuition", "fee", "fees", "payment", "scholarship", "financial", "aid"},
        "location": "Finance Office",
        "response": "The Finance Office can direct questions about tuition, fees, and payments.",
    },
    "Student Services": {
        "keywords": {"card", "identity", "counseling", "counselling", "housing"},
        "location": "Student Center",
        "response": "The Student Center can direct you to general student services.",
    },
}

TOKEN_PATTERN = re.compile(r"[^\W_]+", flags=re.UNICODE)
FALLBACK = (
    "I couldn't identify a campus service from that request. Please rephrase it "
    "or ask the Helpdesk for assistance."
)
LIMITATION = (
    "This practice guide is not an official directory or source of university policy."
)


def normalize_tokens(query: str) -> tuple[str, ...]:
    normalized = unicodedata.normalize("NFKC", query).casefold()
    return tuple(TOKEN_PATTERN.findall(normalized))


def bfs_route(graph, start: str, goal: str):
    """Return a shortest path and BFS expansion order for an unweighted graph."""
    if start not in graph or goal not in graph:
        raise ValueError("start and goal must be locations in the campus map")
    if any(
        neighbor not in graph
        for neighbors in graph.values()
        for neighbor in neighbors
    ):
        raise ValueError("campus map contains an edge to an unknown location")

    queue = deque([start])
    parent = {start: None}
    expanded = []
    while queue:
        current = queue.popleft()
        expanded.append(current)
        if current == goal:
            path = []
            node = goal
            while node is not None:
                path.append(node)
                node = parent[node]
            return tuple(reversed(path)), tuple(expanded)
        for neighbor in graph[current]:
            if neighbor not in parent:
                parent[neighbor] = current
                queue.append(neighbor)
    return None, tuple(expanded)


def answer_query(query: str, graph=CAMPUS_MAP) -> dict:
    tokens = normalize_tokens(query)
    token_set = set(tokens)
    for service, details in SERVICES.items():
        matched = token_set.intersection(details["keywords"])
        if matched:
            location = details["location"]
            path, expanded = bfs_route(graph, START, location)
            if path is None:
                raise ValueError("no route from the Helpdesk to " + location)
            return {
                "query": query,
                "tokens": tokens,
                "service": service,
                "matched_keywords": tuple(sorted(matched)),
                "location": location,
                "path": path,
                "expanded": expanded,
                "response": details["response"],
            }
    return {
        "query": query,
        "tokens": tokens,
        "service": None,
        "matched_keywords": (),
        "location": None,
        "path": (),
        "expanded": (),
        "response": FALLBACK,
    }


def print_answer(result: dict) -> None:
    print("Query:", result["query"])
    print("Normalized tokens:", list(result["tokens"]))
    if result["service"] is None:
        print("Matched service: none")
        print("BFS expansion: not run")
        print("Route: unavailable")
    else:
        print("Matched service:", result["service"])
        print("Matched keywords:", ", ".join(result["matched_keywords"]))
        print("BFS expansion:", " -> ".join(result["expanded"]))
        print("Route:", " -> ".join(result["path"]))
    print("Response:", result["response"])
    print("Limit:", LIMITATION)
    print()


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "query", nargs="*", help="student request; omit it for interactive mode"
    )
    args = parser.parse_args(argv)
    if args.query:
        print_answer(answer_query(" ".join(args.query)))
        return

    print("Student Campus Guide. Type exit to stop.")
    while True:
        try:
            query = input("Request: ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if query.strip().casefold() == "exit":
            return
        print_answer(answer_query(query))


if __name__ == "__main__":
    main()
