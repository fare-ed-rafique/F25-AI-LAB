"""Recommend stored FAQ questions for a partial query."""

from guided_chatbot import build_bot


def main():
    engine = build_bot()
    query = "assignment upload"
    print("Suggested questions:")
    for record, score in engine.search(query, k=3):
        if score > 0:
            print("{} ({:.3f})".format(record["question"], score))


if __name__ == "__main__":
    main()
