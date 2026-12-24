"""Check model token lengths before encoding text."""

from sentence_transformers import SentenceTransformer


def main() -> None:
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2", device="cpu"
    )
    for label, text in (
        ("short", "Reset my password."),
        ("long", "password " * 300),
    ):
        token_count = len(
            model.tokenizer(text, truncation=False)["input_ids"]
        )
        fits = token_count <= model.max_seq_length
        print(
            label,
            "tokens:",
            token_count,
            "limit:",
            model.max_seq_length,
            "fits:",
            fits,
        )


if __name__ == "__main__":
    main()
