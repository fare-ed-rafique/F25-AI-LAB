"""Interactive, confirmation-based document evidence retriever."""

import json
from pathlib import Path

from lab6_search import Retriever
from task2_chunks import make_chunks


def main():
    root = Path(__file__).parent
    corpus = json.loads((root / "corpus.json").read_text(encoding="utf-8"))
    summary_path = root / "retrieval_summary.json"
    if summary_path.exists():
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        strategy = summary["selected_strategy"]
        backend = summary["selected_backend"]
    else:
        strategy, backend = "sentence", "tfidf"
        print("Evaluation summary missing; using sentence/TF-IDF fallback.")

    chunks = make_chunks(corpus, strategy)
    engine = Retriever(chunks, backend=backend)
    print(
        "Evidence assistant ({}/{}). Type exit to stop.".format(strategy, backend)
    )
    while True:
        try:
            query = input("Question: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if query.strip().casefold() == "exit":
            break
        if not query.strip():
            print("Please enter a question.")
            continue
        hits = engine.search(query, k=3)
        if not hits:
            print("No candidate evidence; rephrase or contact a human.")
            continue
        print("Candidate evidence; relevance and currency must be checked:")
        for number, (record, score) in enumerate(hits, 1):
            print(
                "{}. {} score={:.3f} source={} characters {}-{}".format(
                    number,
                    record["id"],
                    score,
                    record["doc"],
                    record["start"],
                    record["end"],
                )
            )
        try:
            chosen = input("Choose 1-3 to inspect; Enter if none apply: ")
        except (EOFError, KeyboardInterrupt):
            print("\nNo answer selected.")
            break
        if not chosen.isdigit() or not 1 <= int(chosen) <= len(hits):
            print("No answer selected. Rephrase or contact a human.")
            continue
        record, _ = hits[int(chosen) - 1]
        print("Retrieved passage:", record["text"])
        print(
            "Source: {} characters {}-{}".format(
                record["doc"], record["start"], record["end"]
            )
        )


if __name__ == "__main__":
    main()
