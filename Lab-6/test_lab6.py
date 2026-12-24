"""Focused tests for token inspection, chunk boundaries, and retrieval."""

import re
import unittest

from guided_chatbot import build_bot, reply
from lab6_search import Retriever
from task2_chunks import make_chunks, sentence_chunks, windows


class TokenAndChatbotTests(unittest.TestCase):
    def test_six_tokenization_inputs_include_empty_and_unicode(self):
        samples = [
            "AI, search!",
            "I can't log in.",
            "help@example.com",
            "CS4944 version 2.1",
            "",
            "یہ ایک مثال ہے",
        ]
        self.assertEqual(len(samples), 6)
        self.assertEqual(re.findall(r"\b\w+\b", ""), [])
        self.assertEqual("CS4944", re.findall(r"\b\w+\b", samples[3])[0])
        self.assertTrue(re.findall(r"\b\w+\b", samples[5]))

    def test_faq_exact_suggestion_empty_and_unsupported(self):
        engine = build_bot()
        self.assertIn("it_help.txt", reply(engine, "How do I reset my password?"))
        self.assertIn("Possible matches", reply(engine, "password recovery"))
        self.assertEqual(reply(engine, ""), "Please enter a question.")
        self.assertIn("No matching FAQ", reply(engine, "volcano geology"))

    def test_retriever_filters_and_handles_empty_query(self):
        engine = Retriever(
            [
                {"id": "one", "region": "PK", "text": "Damaged parcel reports."},
                {"id": "two", "region": "OTHER", "text": "Damaged parcel reports."},
            ]
        )
        self.assertEqual(engine.search(""), [])
        hits = engine.search("damaged parcel", filters={"region": "PK"})
        self.assertEqual([record["id"] for record, _ in hits], ["one"])


class ChunkTests(unittest.TestCase):
    def test_empty_short_and_invalid_window_parameters(self):
        self.assertEqual(windows(""), [])
        self.assertEqual(windows("short text", size=40, overlap=0), [(0, 10)])
        with self.assertRaises(ValueError):
            windows("a b", size=2, overlap=2)
        with self.assertRaises(ValueError):
            windows("a b", size=0, overlap=0)

    def test_sentence_chunk_long_sentence_fallback_and_source_offsets(self):
        long_text = " ".join(["word"] * 95) + "."
        spans = sentence_chunks(long_text, size=40)
        self.assertEqual([len(long_text[a:b].split()) for a, b in spans], [40, 40, 15])
        docs = {"sample": "One sentence. Another sentence. "}
        for strategy in ("0", "10", "sentence"):
            for record in make_chunks(docs, strategy):
                self.assertEqual(
                    record["text"],
                    docs[record["doc"]][record["start"] : record["end"]],
                )
                self.assertFalse(record["text"].endswith(" "))

    def test_overlapping_windows_duplicate_words(self):
        text = " ".join("w{}".format(index) for index in range(50))
        no_overlap = windows(text, size=40, overlap=0)
        overlap = windows(text, size=40, overlap=10)
        self.assertEqual(len(no_overlap), 2)
        self.assertEqual(len(overlap), 2)
        overlap_tokens = sum(len(text[a:b].split()) for a, b in overlap)
        self.assertGreater(overlap_tokens, len(text.split()))


if __name__ == "__main__":
    unittest.main()
