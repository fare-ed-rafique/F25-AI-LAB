"""Tests for Lab 7 tokenization, rule routing, and BFS."""

import unittest

from lab7_helpdesk import (
    START,
    SUPPORT_GRAPH,
    analyze_query,
    breadth_first_search,
    tokenize,
)


class TokenAndRoutingTests(unittest.TestCase):
    def test_tokenizer_normalizes_case_and_punctuation(self):
        self.assertEqual(
            tokenize("Where can I get help with REGISTRATION?"),
            ("where", "can", "i", "get", "help", "with", "registration"),
        )
        self.assertEqual(tokenize("?!"), ())

    def test_rules_route_queries_to_expected_locations(self):
        cases = {
            "Where can I get help with registration?": "Registrar",
            "How can I reset my campus password?": "IT Support",
            "Where can I find books to borrow?": "Library",
            "Who can explain my tuition payment?": "Financial Aid",
            "I need information about financial aid": "Financial Aid",
            "Where do I get a student ID card?": "Student Services",
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                result = analyze_query(query)
                self.assertEqual(result.destination, expected)
                self.assertEqual(result.path[0], START)
                self.assertEqual(result.path[-1], expected)
                self.assertTrue(result.response.startswith("Ask"))

    def test_unknown_and_empty_queries_use_safe_fallback(self):
        for query in ("", "What is the best pizza in town?", "?!"):
            with self.subTest(query=query):
                result = analyze_query(query)
                self.assertIsNone(result.destination)
                self.assertEqual(result.path, ())
                self.assertIn("couldn't match", result.response)

    def test_keyword_priority_is_deterministic(self):
        result = analyze_query("registration password")
        self.assertEqual(result.destination, "Registrar")


class BreadthFirstSearchTests(unittest.TestCase):
    def test_bfs_returns_a_shortest_valid_path_and_expansion_trace(self):
        path, expanded = breadth_first_search(
            SUPPORT_GRAPH, START, "Financial Aid"
        )
        self.assertEqual(path, ("Helpdesk", "Student Services", "Financial Aid"))
        self.assertEqual(expanded[0], START)
        for left, right in zip(path, path[1:]):
            self.assertIn(right, SUPPORT_GRAPH[left])

    def test_bfs_start_goal_unreachable_and_invalid_nodes(self):
        path, expanded = breadth_first_search(SUPPORT_GRAPH, "Library", "Library")
        self.assertEqual(path, ("Library",))
        self.assertEqual(expanded, ("Library",))
        path, _ = breadth_first_search(
            {"Helpdesk": (), "Registrar": ()}, "Helpdesk", "Registrar"
        )
        self.assertIsNone(path)
        with self.assertRaises(ValueError):
            breadth_first_search(SUPPORT_GRAPH, "Unknown", "Registrar")
        with self.assertRaises(ValueError):
            breadth_first_search({"Helpdesk": ("Missing",)}, "Helpdesk", "Helpdesk")


if __name__ == "__main__":
    unittest.main()
