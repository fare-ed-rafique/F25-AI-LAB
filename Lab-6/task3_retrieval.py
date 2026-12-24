"""Evaluate three chunking strategies with TF-IDF and sentence embeddings."""

import csv
import json
import time
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from task2_chunks import make_chunks


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
STRATEGIES = ("0", "10", "sentence")
BACKENDS = ("tfidf", "embedding")


def load_inputs(root: Path):
    corpus = json.loads((root / "corpus.json").read_text(encoding="utf-8"))
    queries = json.loads((root / "queries.json").read_text(encoding="utf-8"))
    if not corpus or not queries:
        raise ValueError("corpus.json and queries.json must be nonempty")
    answerable = [item for item in queries if item["doc"] is not None]
    unanswerable = [item for item in queries if item["doc"] is None]
    if len(answerable) < 8 or len(unanswerable) < 2:
        raise ValueError("evaluation needs at least 8 answerable and 2 unanswerable queries")
    for query in queries:
        if query["split"] not in {"dev", "test"}:
            raise ValueError("query split must be dev or test")
        if query["doc"] is not None:
            if query["doc"] not in corpus:
                raise ValueError("query references missing document " + query["doc"])
            if not query["evidence"] or query["evidence"] not in corpus[query["doc"]]:
                raise ValueError("labeled evidence must be an exact source substring")
    for split in ("dev", "test"):
        if sum(item["doc"] is not None for item in queries if item["split"] == split) < 4:
            raise ValueError("dev and test each require at least four answerable queries")
    return corpus, queries


def retrieval_metrics(scores, chunks, items):
    scores = np.asarray(scores)
    hits = []
    reciprocal_ranks = []
    for row, item in zip(scores, items):
        if item["doc"] is None:
            continue
        top = np.argsort(-row, kind="stable")[:3]
        relevant_ranks = [
            rank
            for rank, index in enumerate(top, 1)
            if chunks[index]["doc"] == item["doc"]
            and item["evidence"] in chunks[index]["text"]
        ]
        hits.append(bool(relevant_ranks))
        reciprocal_ranks.append(1 / relevant_ranks[0] if relevant_ranks else 0.0)
    if not hits:
        return {"hit_at_3": None, "mrr_at_3": None, "answerable_queries": 0}
    return {
        "hit_at_3": float(np.mean(hits)),
        "mrr_at_3": float(np.mean(reciprocal_ranks)),
        "answerable_queries": len(hits),
    }


def make_records(scores, chunks, queries, strategy, backend):
    records = []
    for row, query in zip(scores, queries):
        top = np.argsort(-row, kind="stable")[:3]
        for rank, index in enumerate(top, 1):
            chunk = chunks[int(index)]
            records.append(
                {
                    "strategy": strategy,
                    "backend": backend,
                    "query": query["query"],
                    "split": query["split"],
                    "answerable": query["doc"] is not None,
                    "relevant_doc": query["doc"] or "",
                    "evidence": query["evidence"] or "",
                    "rank": rank,
                    "score": float(row[index]),
                    "chunk_id": chunk["id"],
                    "doc": chunk["doc"],
                    "source": chunk["source"],
                    "start": chunk["start"],
                    "end": chunk["end"],
                    "relevant": bool(
                        query["doc"] is not None
                        and chunk["doc"] == query["doc"]
                        and query["evidence"] in chunk["text"]
                    ),
                    "text": chunk["text"],
                }
            )
    return records


def main():
    root = Path(__file__).parent
    corpus, queries = load_inputs(root)
    print("Dataset: {} documents, {} queries".format(len(corpus), len(queries)))
    print("Answerable: {}; unanswerable: {}".format(
        sum(item["doc"] is not None for item in queries),
        sum(item["doc"] is None for item in queries),
    ))

    start = time.perf_counter()
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(MODEL_NAME, device="cpu")
    model_load_seconds = time.perf_counter() - start
    print("Model load seconds: {:.3f}".format(model_load_seconds))
    print("Model max_seq_length:", model.max_seq_length)

    summaries = {}
    logs = []
    for strategy in STRATEGIES:
        chunks = make_chunks(corpus, strategy)
        if not chunks:
            raise ValueError("chunk strategy produced no chunks: " + strategy)
        texts = [chunk["text"] for chunk in chunks]
        token_lengths = [
            len(model.tokenizer(text, truncation=False)["input_ids"])
            for text in texts + [item["query"] for item in queries]
        ]
        if max(token_lengths) > model.max_seq_length:
            raise ValueError(
                "model input limit exceeded for strategy {} ({} > {})".format(
                    strategy, max(token_lengths), model.max_seq_length
                )
            )
        print(
            "Strategy {}: {} chunks; max model input {} tokens".format(
                strategy, len(chunks), max(token_lengths)
            )
        )

        for backend in BACKENDS:
            index_start = time.perf_counter()
            if backend == "tfidf":
                vectorizer = TfidfVectorizer()
                chunk_vectors = vectorizer.fit_transform(texts)
                query_vectors = vectorizer.transform(
                    [item["query"] for item in queries]
                )
                query_encode_seconds = 0.0
                index_seconds = time.perf_counter() - index_start
                search_start = time.perf_counter()
                scores = (query_vectors @ chunk_vectors.T).toarray()
                search_seconds = time.perf_counter() - search_start
            else:
                chunk_vectors = model.encode(
                    texts, normalize_embeddings=True, show_progress_bar=False
                )
                index_seconds = time.perf_counter() - index_start
                query_start = time.perf_counter()
                query_vectors = model.encode(
                    [item["query"] for item in queries],
                    normalize_embeddings=True,
                    show_progress_bar=False,
                )
                query_encode_seconds = time.perf_counter() - query_start
                search_start = time.perf_counter()
                scores = query_vectors @ chunk_vectors.T
                search_seconds = time.perf_counter() - search_start
            scores = np.asarray(scores)

            config = "{}|{}".format(strategy, backend)
            summaries[config] = {
                "strategy": strategy,
                "backend": backend,
                "chunk_count": len(chunks),
                "max_model_tokens": max(token_lengths),
                "index_seconds": index_seconds,
                "query_encode_seconds": query_encode_seconds,
                "search_seconds": search_seconds,
                "metrics": {},
            }
            for split in ("dev", "test"):
                indices = [
                    index for index, item in enumerate(queries)
                    if item["split"] == split
                ]
                split_items = [queries[index] for index in indices]
                metrics = retrieval_metrics(scores[indices], chunks, split_items)
                summaries[config]["metrics"][split] = metrics
                print(
                    "{} {} {}: Hit@3={} MRR@3={} answerable={} chunks={} "
                    "index/query-encode/search={:.4f}/{:.4f}/{:.4f}s".format(
                        strategy,
                        backend,
                        split,
                        metrics["hit_at_3"],
                        metrics["mrr_at_3"],
                        metrics["answerable_queries"],
                        len(chunks),
                        index_seconds,
                        query_encode_seconds,
                        search_seconds,
                    )
                )

            config_logs = make_records(scores, chunks, queries, strategy, backend)
            logs.extend(config_logs)
            for record in config_logs:
                print(
                    "TOP {} {} {} rank={} score={:.4f} {} [{}:{}] relevant={} text={!r}".format(
                        record["strategy"],
                        record["backend"],
                        record["query"],
                        record["rank"],
                        record["score"],
                        record["chunk_id"],
                        record["start"],
                        record["end"],
                        record["relevant"],
                        record["text"],
                    )
                )

    dev_configs = [
        (key, value)
        for key, value in summaries.items()
        if value["metrics"]["dev"]["hit_at_3"] is not None
    ]
    selected_key, selected = max(
        dev_configs,
        key=lambda pair: (
            pair[1]["metrics"]["dev"]["hit_at_3"],
            pair[1]["metrics"]["dev"]["mrr_at_3"],
            -pair[1]["chunk_count"],
        ),
    )
    summary = {
        "model": MODEL_NAME,
        "device": "cpu",
        "max_seq_length": model.max_seq_length,
        "model_load_seconds": model_load_seconds,
        "selection_rule": "Best dev Hit@3, then dev MRR@3, then fewer chunks; no test retuning.",
        "selected_config": selected_key,
        "selected_strategy": selected["strategy"],
        "selected_backend": selected["backend"],
        "configurations": summaries,
    }
    (root / "retrieval_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    with (root / "retrieval_log.csv").open(
        "w", newline="", encoding="utf-8"
    ) as stream:
        writer = csv.DictWriter(stream, fieldnames=list(logs[0]))
        writer.writeheader()
        writer.writerows(logs)

    print("Selected on development only:", selected_key)
    print("Wrote retrieval_log.csv and retrieval_summary.json")


if __name__ == "__main__":
    main()
