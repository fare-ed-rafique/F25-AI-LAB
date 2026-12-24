"""Conservative command-line FAQ chatbot: exact answers, otherwise suggestions."""

import argparse

from lab6_search import Retriever


FAQ = [
    {
        "id": "faq:password",
        "question": "How do I reset my password?",
        "answer": "Use the recovery link on the login page.",
        "source": "it_help.txt",
    },
    {
        "id": "faq:submit",
        "question": "Where do I submit my assignment?",
        "answer": "Use the assignment upload page in the learning portal.",
        "source": "assessment.txt",
    },
    {
        "id": "faq:late",
        "question": "Can illness justify a late submission?",
        "answer": "Request an extension with medical evidence before the deadline.",
        "source": "handbook.txt",
    },
    {
        "id": "faq:parcel",
        "question": "What should I do if a parcel is damaged?",
        "answer": "Contact support within 48 hours and attach photographs.",
        "source": "returns_guide.txt",
    },
    {
        "id": "faq:printer",
        "question": "What should I check for blank printer pages?",
        "answer": "Check ink, run the cleaning utility, then print a test page.",
        "source": "device_guide.txt",
    },
]


def build_bot(backend="tfidf", model=None):
    records = [
        dict(item, text=item["question"] + " " + item["answer"]) for item in FAQ
    ]
    return Retriever(records, backend=backend, model=model)


def reply(engine, query):
    if not query.strip():
        return "Please enter a question."
    for item in FAQ:
        if query.strip().casefold() == item["question"].casefold():
            return "{} [source: {}]".format(item["answer"], item["source"])
    hits = engine.search(query)
    if not hits:
        return "No matching FAQ. Please contact the help desk."
    lines = ["Possible matches; choose or rephrase your question:"]
    for record, score in hits:
        lines.append("{} (similarity {:.3f})".format(record["question"], score))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=["tfidf", "embedding"], default="tfidf")
    args = parser.parse_args()
    engine = build_bot(args.backend)
    print("FAQ assistant. Type exit to stop.")
    while True:
        try:
            query = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if query.strip().casefold() == "exit":
            break
        print("Bot:", reply(engine, query))


if __name__ == "__main__":
    main()
