"""Unit tests for labeled retrieval metric semantics."""

import unittest

from task3_retrieval import retrieval_metrics


class RetrievalMetricTests(unittest.TestCase):
    def test_hit_and_reciprocal_rank_at_three(self):
        chunks = [
            {"doc": "a", "text": "complete evidence"},
            {"doc": "b", "text": "other"},
            {"doc": "a", "text": "complete evidence"},
            {"doc": "c", "text": "none"},
        ]
        queries = [
            {"doc": "a", "evidence": "complete evidence"},
            {"doc": "a", "evidence": "complete evidence"},
        ]
        scores = [
            [0.9, 0.8, 0.1, 0.0],
            [0.9, 0.95, 0.7, 0.0],
        ]
        metrics = retrieval_metrics(scores, chunks, queries)
        self.assertEqual(metrics["hit_at_3"], 1.0)
        self.assertAlmostEqual(metrics["mrr_at_3"], 0.75)

    def test_unanswerable_queries_are_excluded(self):
        metrics = retrieval_metrics(
            [[0.9]], [{"doc": "a", "text": "candidate"}], [{"doc": None, "evidence": None}]
        )
        self.assertIsNone(metrics["hit_at_3"])
        self.assertEqual(metrics["answerable_queries"], 0)


if __name__ == "__main__":
    unittest.main()
