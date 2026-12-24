"""Focused tests for the Lab 4 A* implementation."""

import unittest

from lab4_astar_audit import (
    GRAPH,
    HEURISTIC,
    OVER_ESTIMATE,
    audit_heuristic,
    independently_sum_path,
    search,
)


class AStarTests(unittest.TestCase):
    def test_supplied_heuristic_is_admissible_and_consistent(self):
        remaining, checks = audit_heuristic(GRAPH, HEURISTIC, "G")
        self.assertEqual(remaining, {"S": 6, "A": 5, "B": 5, "C": 3, "G": 0})
        self.assertTrue(all(HEURISTIC[node] <= remaining[node] for node in GRAPH))
        self.assertTrue(all(check[-1] for check in checks))

    def test_a_star_and_ucs_optimal_route_and_expansion_counts(self):
        guided = search(GRAPH, HEURISTIC, "S", "G")
        ucs = search(GRAPH, {node: 0 for node in GRAPH}, "S", "G")
        self.assertEqual(guided.path, ["S", "A", "C", "G"])
        self.assertEqual(guided.cost, 6)
        self.assertEqual(guided.processed, ["S", "A", "C", "G"])
        self.assertEqual(guided.expanded, ["S", "A", "C"])
        self.assertEqual(ucs.path, guided.path)
        self.assertEqual(ucs.cost, 6)
        self.assertEqual(ucs.processed, ["S", "A", "C", "B", "G"])
        self.assertEqual(ucs.expanded, ["S", "A", "C", "B"])
        self.assertEqual(independently_sum_path(GRAPH, guided.path), 6)

    def test_overestimate_can_return_suboptimal_route(self):
        remaining, checks = audit_heuristic(GRAPH, OVER_ESTIMATE, "G")
        result = search(GRAPH, OVER_ESTIMATE, "S", "G")
        self.assertEqual(remaining["C"], 3)
        self.assertEqual(OVER_ESTIMATE["C"], 10)
        self.assertFalse(all(OVER_ESTIMATE[node] <= remaining[node] for node in GRAPH))
        self.assertEqual(result.path, ["S", "B", "G"])
        self.assertEqual(result.cost, 9)
        self.assertEqual(result.expanded, ["S", "A", "B"])

    def test_start_goal_unreachable_and_stale_entries(self):
        self.assertEqual(search(GRAPH, HEURISTIC, "S", "S").cost, 0)
        disconnected = {"S": [("A", 1)], "A": [], "G": []}
        result = search(disconnected, {"S": 0, "A": 0, "G": 0}, "S", "G")
        self.assertIsNone(result.path)
        self.assertEqual(result.processed, ["S", "A"])

        stale_graph = {
            "S": [("A", 5), ("B", 1)],
            "A": [("G", 1)],
            "B": [("A", 1)],
            "G": [],
        }
        stale = search(stale_graph, {node: 0 for node in stale_graph}, "S", "G")
        self.assertEqual(stale.path, ["S", "B", "A", "G"])
        self.assertEqual(stale.cost, 3)
        self.assertEqual(stale.processed.count("A"), 1)

    def test_rejects_negative_edge_and_missing_heuristic(self):
        with self.assertRaises(ValueError):
            search({"S": [("G", -1)], "G": []}, {"S": 0, "G": 0}, "S", "G")
        with self.assertRaises(ValueError):
            search({"S": [("G", 1)], "G": []}, {"S": 0}, "S", "G")


if __name__ == "__main__":
    unittest.main()
