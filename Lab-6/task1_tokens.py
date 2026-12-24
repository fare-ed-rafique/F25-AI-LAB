"""Compare whitespace, Unicode word-like, and optional model subword tokens."""

import argparse
import re
import sys


SAMPLES = [
    "AI, search!",
    "I can't log in.",
    "help@example.com",
    "CS4944 version 2.1",
    "",
    "یہ ایک مثال ہے",
]


def inspect_tokens(samples=SAMPLES) -> None:
    for text in samples:
        whitespace = text.split()
        word_like = re.findall(r"\b\w+\b", text, flags=re.UNICODE)
        print("Original:", repr(text))
        print("  whitespace ({}) : {}".format(len(whitespace), whitespace))
        print("  word-like  ({}) : {}".format(len(word_like), word_like))


def inspect_model_tokens(samples) -> None:
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2", device="cpu"
    )
    for text in samples:
        print("Model subwords for {!r}: {}".format(text, model.tokenizer.tokenize(text)))


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--model",
        action="store_true",
        help="download/load the encoder and show subwords for two English examples",
    )
    args = parser.parse_args()
    inspect_tokens()
    if args.model:
        inspect_model_tokens(SAMPLES[:2])


if __name__ == "__main__":
    main()
