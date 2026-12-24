"""Create a reproducible synthetic corpus and labeled retrieval queries."""

import json
import argparse
from pathlib import Path


PRELUDE = (
    "This synthetic reference document is provided for retrieval practice only. "
    "It illustrates how source wording, exceptions, dates, and document boundaries "
    "affect search. No statement here represents an actual university, employer, "
    "product, or service policy. Review the source carefully."
)

RULES = {
    "late": (
        "Late submission is normally penalized. Illness extensions require medical "
        "evidence before the deadline.",
        "The assessment handbook distinguishes ordinary late work from a documented "
        "illness request.",
    ),
    "password": (
        "Forgotten passwords can be reset using the recovery link on the login page. "
        "Never share recovery codes with another person.",
        "The help desk recommends checking the official sign-in page before opening "
        "a support request.",
    ),
    "assignment": (
        "Upload assignments through the learning portal. Submit the final file as a PDF.",
        "The coursework guide describes file preparation and portal submission for "
        "practice exercises.",
    ),
    "contractor_current": (
        "Contractors may work remotely only when the signed contract explicitly "
        "permits remote work. Employee approval rules do not replace this condition.",
        "This current synthetic agreement guide applies to contractor arrangements "
        "reviewed during the 2025 policy period.",
    ),
    "contractor_archived": (
        "The archived 2023 guide allowed contractors to request remote work with "
        "supervisor approval. This older passage may conflict with current contracts.",
        "This record is retained only to test version conflicts and must not be "
        "treated as the current rule.",
    ),
    "printer": (
        "For blank printer pages, check ink levels and run the printer cleaning "
        "utility. Print a test page after cleaning.",
        "The device guide applies to the listed printer workflow and does not "
        "describe scanner image problems.",
    ),
}

TAIL = (
    "Readers should identify the applicable section, preserve the surrounding "
    "wording, and check whether any exception changes the general instruction. "
    "Search results are pointers to source material rather than verified answers. "
    "A reviewer should open the full document, confirm its title and version, and "
    "read the complete condition before relying on it. If two passages disagree, "
    "prefer neither automatically; compare publication dates, scope, and authority, "
    "then ask the responsible owner. The examples are deliberately synthetic and "
    "should not be used for real decisions. Keep source identifiers and character "
    "offsets attached to every extracted passage. When a search misses relevant "
    "evidence, inspect the query language, chunk boundary, overlap setting, and "
    "ranking method. Record both useful and misleading matches during evaluation. "
    "This document contains ordinary explanatory context so retrieval can be "
    "tested across realistic passage lengths and boundaries."
)

corpus = {}
evidence = {}
for document_id, (rule, context) in RULES.items():
    text = "{} {} {} {}".format(PRELUDE, rule, context, TAIL)
    word_count = len(text.split())
    if not 150 <= word_count <= 250:
        raise ValueError("{} has {} words, expected 150-250".format(document_id, word_count))
    corpus[document_id] = text
    evidence[document_id] = rule

queries = [
    {
        "query": "What evidence is needed for an illness extension?",
        "doc": "late",
        "evidence": evidence["late"],
        "split": "dev",
    },
    {
        "query": "How can I reset a forgotten password?",
        "doc": "password",
        "evidence": evidence["password"],
        "split": "dev",
    },
    {
        "query": "Where should I upload coursework and what format is required?",
        "doc": "assignment",
        "evidence": evidence["assignment"],
        "split": "dev",
    },
    {
        "query": "What is the current remote-work condition for contractors?",
        "doc": "contractor_current",
        "evidence": evidence["contractor_current"],
        "split": "dev",
    },
    {
        "query": "My printer has power but pages come out blank. What should I check?",
        "doc": "printer",
        "evidence": evidence["printer"],
        "split": "test",
    },
    {
        "query": "How do I regain access to my account?",
        "doc": "password",
        "evidence": evidence["password"],
        "split": "test",
    },
    {
        "query": "How do I hand in my final coursework file?",
        "doc": "assignment",
        "evidence": evidence["assignment"],
        "split": "test",
    },
    {
        "query": "I was sick; can a late submission be excused, and what proof is needed?",
        "doc": "late",
        "evidence": evidence["late"],
        "split": "test",
    },
    {"query": "What are tomorrow's international flight prices?", "doc": None, "evidence": None, "split": "test"},
    {"query": "Who won the city football final last night?", "doc": None, "evidence": None, "split": "test"},
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace existing corpus/query JSON files created by this script",
    )
    args = parser.parse_args()
    for filename, data in (("corpus.json", corpus), ("queries.json", queries)):
        path = Path(filename)
        if path.exists() and not args.overwrite:
            raise FileExistsError("Refusing to overwrite " + filename)
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    print("Created corpus.json and queries.json")
    for document_id, text in corpus.items():
        print("{}: {} whitespace words".format(document_id, len(text.split())))


if __name__ == "__main__":
    main()
