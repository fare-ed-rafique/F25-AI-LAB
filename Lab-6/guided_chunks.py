"""Demonstrate fixed windows and sentence-aware chunks with source offsets."""

from task2_chunks import sentence_chunks, windows


TEXT = (
    "Late work is penalized. Illness may qualify for an extension when medical "
    "evidence is provided. Ask the coordinator first."
)


def main() -> None:
    for label, spans in (
        ("word windows", windows(TEXT, size=12, overlap=4)),
        ("sentence aware", sentence_chunks(TEXT, size=12)),
    ):
        print(label)
        for start, end in spans:
            print(start, end, repr(TEXT[start:end]))
            assert 0 <= start < end <= len(TEXT)


if __name__ == "__main__":
    main()
