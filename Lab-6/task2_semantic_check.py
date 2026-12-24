"""Compare TF-IDF and real sentence embeddings on chunked synthetic text."""

import json
from pathlib import Path

from lab6_search import Retriever, show_hits
from task2_chunks import make_chunks


def main():
    root = Path(__file__).parent
    documents = json.loads((root / "corpus.json").read_text(encoding="utf-8"))
    records = make_chunks(documents, "sentence")
    queries = [
        "How can I regain access to my account?",
        "My package arrived broken; what steps should I take?",
        "What condition applies to remote work by contractors?",
    ]
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2", device="cpu"
    )
    for backend in ("tfidf", "embedding"):
        engine = Retriever(records, backend=backend, model=model)
        print("Backend:", backend)
        for query in queries:
            print("Query:", query)
            show_hits(engine.search(query, k=2))


if __name__ == "__main__":
    main()
