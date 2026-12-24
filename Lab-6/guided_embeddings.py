"""Compare a query to passages using a real CPU sentence encoder."""

import numpy as np
from sentence_transformers import SentenceTransformer


def main() -> None:
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2", device="cpu"
    )
    passages = [
        "Reset a forgotten password using the recovery link.",
        "Submit assignments through the learning portal.",
        "Check ink levels when a printer produces blank pages.",
    ]
    passage_vectors = model.encode(passages, normalize_embeddings=True)
    query_vectors = model.encode(
        ["How can I recover my login?"], normalize_embeddings=True
    )
    scores = (query_vectors @ passage_vectors.T)[0]
    print("Embedding shape:", passage_vectors.shape)
    for index in np.argsort(-scores, kind="stable"):
        print(index, round(float(scores[index]), 3), passages[index])
    assert np.allclose(np.linalg.norm(passage_vectors, axis=1), 1, atol=1e-5)
    print(
        "Scores are cosine similarities, not probabilities or evidence of correctness."
    )


if __name__ == "__main__":
    main()
