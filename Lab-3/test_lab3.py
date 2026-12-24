"""Focused tests for the Lab 3 uninformed search implementations."""

import unittest

from lab3_depth_search import CUTOFF, FAILURE, FOUND, depth_limited_search
from lab3_search import GRAPH, breadth_first_search, depth_first_search
from lab3_ucs import (
    WEIGHTED_GRAPH,
    breadth_first_path,
    path_cost,
    uniform_cost_search,
)


class SearchTests(unittest.TestCase):
    def test_original_graph_paths_and_processing_orders(self):
        bfs = breadth_first_search(GRAPH, "A", "G")
        dfs = depth_first_search(GRAPH, "A", "G")
        self.assertEqual(bfs.path, ["A", "B", "E", "G"])
        self.assertEqual(bfs.processed, list("ABCDEFG"))
        self.assertEqual(dfs.path, ["A", "B", "E", "G"])
        self.assertEqual(dfs.processed, ["A", "B", "D", "E", "G"])

    def test_dls_limit_status_and_path(self):
        self.assertEqual(depth_limited_search(GRAPH, "A", "G", 1).status, CUTOFF)
        self.assertEqual(depth_limited_search(GRAPH, "A", "G", 2).status, CUTOFF)
        found = depth_limited_search(GRAPH, "A", "G", 3)
        self.assertEqual(found.status, FOUND)
        self.assertEqual(found.path, ["A", "B", "E", "G"])
        self.assertEqual(depth_limited_search(GRAPH, "A", "G", 4).status, FOUND)

    def test_start_goal_unreachable_and_cycle(self):
        self.assertEqual(breadth_first_search(GRAPH, "A", "A").path, ["A"])
        disconnected = {"A": ["B"], "B": [], "G": []}
        self.assertIsNone(breadth_first_search(disconnected, "A", "G").path)
        cycle = {"A": ["B"], "B": ["A"], "G": []}
        result = depth_limited_search(cycle, "A", "G", 4)
        self.assertEqual(result.status, FAILURE)
        self.assertEqual(result.processed, ["A", "B"])

    def test_bfs_and_ucs_cost_comparison(self):
        bfs_path = breadth_first_path(WEIGHTED_GRAPH, "A", "G")
        ucs_path, ucs_cost, processed = uniform_cost_search(
            WEIGHTED_GRAPH, "A", "G"
        )
        self.assertEqual(bfs_path, ["A", "C", "G"])
        self.assertEqual(path_cost(WEIGHTED_GRAPH, bfs_path), 12)
        self.assertEqual(ucs_path, ["A", "B", "E", "G"])
        self.assertEqual(ucs_cost, 3)
        self.assertEqual(path_cost(WEIGHTED_GRAPH, ucs_path), 3)
        self.assertEqual(processed, ["A", "B", "E", "D", "G"])

    def test_ucs_rejects_negative_edges(self):
        with self.assertRaises(ValueError):
            uniform_cost_search({"A": [("G", -1)], "G": []}, "A", "G")


if __name__ == "__main__":
    unittest.main()
