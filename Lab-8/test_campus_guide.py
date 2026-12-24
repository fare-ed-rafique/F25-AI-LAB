"""Tests for the Lab 8 campus service guide."""

import io
import unittest
from contextlib import redirect_stdout

from campus_guide import (
    CAMPUS_MAP,
    LIMITATION,
    SERVICES,
    START,
    answer_query,
    bfs_route,
    normalize_tokens,
    print_answer,
)


class CampusGuideTests(unittest.TestCase):
    def test_normalization_handles_case_unicode_and_punctuation(self):
        self.assertEqual(
            normalize_tokens("Where is the LIBRARY?"),
            ("where", "is", "the", "library"),
        )
        self.assertEqual(normalize_tokens("?!"), ())
        self.assertEqual(normalize_tokens("ＣＯＵＲＳＥ"), ("course",))

    def test_dictionary_rules_cover_five_services(self):
        self.assertGreaterEqual(len(SERVICES), 4)
        cases = {
            "Where is the registration office?": "Registration",
            "I need help with the library": "Library",
            "My campus wifi login does not work": "Technology",
            "I have a question about financial aid": "Finance",
            "Where do I get a student card?": "Student Services",
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                result = answer_query(query)
                self.assertEqual(result["service"], expected)
                self.assertEqual(result["path"][0], START)
                self.assertEqual(result["path"][-1], SERVICES[expected]["location"])
        stream = io.StringIO()
        with redirect_stdout(stream):
            print_answer(answer_query("I need help with the library"))
        self.assertIn(LIMITATION, stream.getvalue())

    def test_unknown_and_empty_queries_fall_back_without_search(self):
        for query in ("", "What is the best pizza in town?", "?!"):
            with self.subTest(query=query):
                result = answer_query(query)
                self.assertIsNone(result["service"])
                self.assertEqual(result["path"], ())
                self.assertEqual(result["expanded"], ())
                self.assertIn("couldn't identify", result["response"])

    def test_dictionary_order_resolves_multiple_matches(self):
        result = answer_query("registration and library")
        self.assertEqual(result["service"], "Registration")


class BfsTests(unittest.TestCase):
    def test_bfs_returns_shortest_path_with_valid_edges(self):
        path, expanded = bfs_route(CAMPUS_MAP, START, "Finance Office")
        self.assertEqual(path, (START, "Student Center", "Finance Office"))
        self.assertEqual(expanded[0], START)
        for current, following in zip(path, path[1:]):
            self.assertIn(following, CAMPUS_MAP[current])

    def test_bfs_edge_cases(self):
        path, expanded = bfs_route({"A": ()}, "A", "A")
        self.assertEqual(path, ("A",))
        self.assertEqual(expanded, ("A",))
        path, _ = bfs_route({"A": (), "B": ()}, "A", "B")
        self.assertIsNone(path)
        with self.assertRaises(ValueError):
            bfs_route(CAMPUS_MAP, "Unknown", "Registrar")
        with self.assertRaises(ValueError):
            bfs_route({"A": ("Missing",)}, "A", "A")


if __name__ == "__main__":
    unittest.main()
