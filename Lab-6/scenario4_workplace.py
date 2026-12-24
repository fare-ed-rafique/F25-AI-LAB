"""Guided synthetic workplace-policy retrieval scenario."""

from lab6_search import Retriever, show_hits


RECORDS = [
    {
        "id": "remote:staff",
        "audience": "employee",
        "text": "Employees may request remote work with manager approval.",
    },
    {
        "id": "remote:contractor",
        "audience": "contractor",
        "text": "Contractors may work remotely only when the signed contract "
        "explicitly permits remote work.",
    },
]


if __name__ == "__main__":
    engine = Retriever(RECORDS)
    show_hits(
        engine.search(
            "remote work", k=1, filters={"audience": "contractor"}
        )
    )
