"""Shared lexical/semantic passage retrieval for Lab 6."""

from typing import Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


class Retriever:
    def __init__(self, records: List[dict], backend: str = "tfidf", model=None):
        if not records or any(not record.get("text", "").strip() for record in records):
            raise ValueError("Provide nonempty records with nonempty text")
        if backend not in {"tfidf", "embedding"}:
            raise ValueError("Use tfidf or embedding")
        self.records = records
        self.backend = backend
        texts = [record["text"] for record in records]

        if backend == "tfidf":
            self.vectorizer = TfidfVectorizer()
            self.matrix = self.vectorizer.fit_transform(texts)
        else:
            if model is None:
                from sentence_transformers import SentenceTransformer

                model = SentenceTransformer(
                    "sentence-transformers/all-MiniLM-L6-v2", device="cpu"
                )
            self.model = model
            self.check_length(texts)
            self.matrix = np.asarray(
                self.model.encode(texts, normalize_embeddings=True)
            )

    def check_length(self, texts: List[str]) -> None:
        for text in texts:
            token_count = len(
                self.model.tokenizer(text, truncation=False)["input_ids"]
            )
            if token_count > self.model.max_seq_length:
                raise ValueError(
                    "Input has {} model tokens; limit is {}".format(
                        token_count, self.model.max_seq_length
                    )
                )

    def search(
        self, query: str, k: int = 3, filters: Optional[Dict[str, str]] = None
    ) -> List[Tuple[dict, float]]:
        if not query.strip() or k <= 0:
            return []

        if self.backend == "tfidf":
            query_vector = self.vectorizer.transform([query])
            if query_vector.nnz == 0:
                return []
            scores = (query_vector @ self.matrix.T).toarray()[0]
        else:
            self.check_length([query])
            query_vector = np.asarray(
                self.model.encode([query], normalize_embeddings=True)
            )[0]
            scores = self.matrix @ query_vector

        allowed = [
            index
            for index, record in enumerate(self.records)
            if all(record.get(key) == value for key, value in (filters or {}).items())
        ]
        ranked = sorted(allowed, key=lambda index: (-float(scores[index]), index))
        return [
            (self.records[index], float(scores[index])) for index in ranked[:k]
        ]


def show_hits(hits: List[Tuple[dict, float]]) -> None:
    if not hits:
        print("No matching records.")
        return
    for record, score in hits:
        print("{} score={:.3f}".format(record["id"], score))
        print(record["text"])
