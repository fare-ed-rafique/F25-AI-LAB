"""Measure chunk sizes, duplication, offsets, and labeled-evidence coverage."""

import json
from pathlib import Path

from task2_chunks import make_chunks


STRATEGIES = ("0", "10", "sentence")


def main():
    root = Path(__file__).parent
    corpus = json.loads((root / "corpus.json").read_text(encoding="utf-8"))
    queries = json.loads((root / "queries.json").read_text(encoding="utf-8"))
    evidence_by_doc = {
        item["doc"]: item["evidence"]
        for item in queries
        if item["doc"] is not None
    }

    for strategy in STRATEGIES:
        chunks = make_chunks(corpus, strategy)
        sizes = [len(chunk["text"].split()) for chunk in chunks]
        original_words = sum(len(text.split()) for text in corpus.values())
        emitted_words = sum(sizes)
        duplication = emitted_words - original_words
        covered = {
            document_id: any(
                chunk["doc"] == document_id and evidence in chunk["text"]
                for chunk in chunks
            )
            for document_id, evidence in evidence_by_doc.items()
        }
        print(
            "{}: chunks={} sizes(min/mean/max)={}/{:.1f}/{} "
            "original_words={} emitted_words={} repeated_words={}".format(
                strategy,
                len(chunks),
                min(sizes),
                sum(sizes) / len(sizes),
                max(sizes),
                original_words,
                emitted_words,
                duplication,
            )
        )
        print("  full labeled evidence in a chunk:", covered)
        for chunk in chunks:
            assert chunk["text"] == corpus[chunk["doc"]][chunk["start"] : chunk["end"]]
            assert 0 < len(chunk["text"].split()) <= 40


if __name__ == "__main__":
    main()
