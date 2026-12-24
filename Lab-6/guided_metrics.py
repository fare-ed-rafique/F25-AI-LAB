"""Calculate Hit@3 and MRR@3 for a small hand-checkable example."""


def retrieval_metrics(rankings, relevant):
    hits, reciprocal_ranks = [], []
    for identifiers, good_ids in zip(rankings, relevant):
        ranks = [
            rank
            for rank, identifier in enumerate(identifiers[:3], 1)
            if identifier in good_ids
        ]
        hits.append(bool(ranks))
        reciprocal_ranks.append(1 / ranks[0] if ranks else 0)
    if not hits:
        raise ValueError("at least one answerable query is required")
    return sum(hits) / len(hits), sum(reciprocal_ranks) / len(reciprocal_ranks)


def main() -> None:
    rankings = [["a", "b", "c"], ["c", "a", "b"], ["x", "y", "z"]]
    relevant = [{"a"}, {"a"}, {"a"}]
    hit, mrr = retrieval_metrics(rankings, relevant)
    print("Hit@3={:.3f}; MRR@3={:.3f}".format(hit, mrr))
    assert abs(hit - 2 / 3) < 1e-9 and abs(mrr - 0.5) < 1e-9


if __name__ == "__main__":
    main()
