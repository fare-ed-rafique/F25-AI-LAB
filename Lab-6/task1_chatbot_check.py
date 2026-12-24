"""Check and print the FAQ chatbot's exact, suggestion, empty, and fallback paths."""

from guided_chatbot import build_bot, reply


def main():
    engine = build_bot()
    cases = [
        ("exact", "How do I reset my password?"),
        ("suggestion", "password recovery"),
        ("empty", ""),
        ("unsupported", "volcano geology"),
    ]
    for label, query in cases:
        response = reply(engine, query)
        print("{} query={!r}\n{}".format(label, query, response))

    assert "it_help.txt" in reply(engine, "How do I reset my password?")
    assert "Possible matches" in reply(engine, "password recovery")
    assert reply(engine, "") == "Please enter a question."
    assert "No matching FAQ" in reply(engine, "volcano geology")
    print("FAQ behavior checks passed.")


if __name__ == "__main__":
    main()
