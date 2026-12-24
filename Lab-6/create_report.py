"""Build the Lab 6 report from the saved, observed experiment results."""

import csv
import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor

from task2_chunks import make_chunks


ROOT = Path(__file__).parent
doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.65)
section.bottom_margin = Inches(0.65)
section.left_margin = Inches(0.65)
section.right_margin = Inches(0.65)
doc.styles["Normal"].font.name = "Arial"
doc.styles["Normal"].font.size = Pt(9)
for style_name in ("Heading 1", "Heading 2", "Heading 3"):
    doc.styles[style_name].font.name = "Arial"
    doc.styles[style_name].font.color.rgb = RGBColor(128, 39, 114)


def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for column, header in enumerate(headers):
        table.rows[0].cells[column].text = str(header)
        for run in table.rows[0].cells[column].paragraphs[0].runs:
            run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for column, value in enumerate(row):
            cells[column].text = str(value)
    doc.add_paragraph()


def add_code_block(text):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(7)


def load_json(filename):
    return json.loads((ROOT / filename).read_text(encoding="utf-8"))


def f3(value):
    return "N/A" if value is None else "{:.3f}".format(value)


corpus = load_json("corpus.json")
queries = load_json("queries.json")
summary = load_json("retrieval_summary.json")
with (ROOT / "retrieval_log.csv").open(encoding="utf-8", newline="") as stream:
    retrieval_rows = list(csv.DictReader(stream))

title = doc.add_heading("ARTIFICIAL INTELLIGENCE LAB", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle = doc.add_paragraph("LAB REPORT - 06")
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
topic = doc.add_paragraph(
    "NLP Fundamentals: Tokenization, Embeddings and Text Chunking"
)
topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph("Course: CAI601400 - Artificial Intelligence Lab")
doc.add_paragraph("Student: Fareed Rafique")
doc.add_paragraph("Roll Number: SU92-BSSEM-F24-070")
doc.add_paragraph("Semester: Fall 2026")
doc.add_page_break()

doc.add_heading("1. Objective, Scope, and Reproduction", level=1)
doc.add_paragraph(
    "This practical builds a traceable retrieval pipeline and compares whitespace "
    "tokens, Unicode word-like tokens, a pretrained sentence encoder, fixed word "
    "windows, sentence-aware chunks, and TF-IDF. All policies and documents in the "
    "corpus are synthetic teaching examples, not university policies. The encoder "
    "runs on CPU; no GPU or paid API is used."
)
add_table(
    ["Item", "Observed setup"],
    [
        ("Corpus", "{} synthetic documents, each 150-250 whitespace words".format(len(corpus))),
        ("Queries", "{} total: 8 answerable and 2 unanswerable".format(len(queries))),
        ("Splits", "4 answerable development queries; 4 held-out answerable test queries; two unanswerable test queries."),
        ("Encoder", "{} on CPU; maximum input {} subword tokens".format(summary["model"], summary["max_seq_length"])),
        ("Model load", "{:.3f} seconds, measured separately".format(summary["model_load_seconds"])),
        ("Metric relevance", "Matching document ID and the full exact labeled evidence substring in one retrieved chunk."),
    ],
)
doc.add_paragraph(
    "From Lab-6, install `python -m pip install -r requirements.txt`, run "
    "`python create_dataset.py` only if the JSON files are absent, then run "
    "`python task1_tokens.py`, `python task1_chatbot_check.py`, "
    "`python task2_chunk_audit.py`, `python task2_semantic_check.py`, "
    "`python task3_retrieval.py`, and `python -m unittest discover -p "
    "\"test*.py\" -v`. The full rankings, text, offsets, and scores are saved in "
    "`retrieval_log.csv`; configuration metrics and timing are in "
    "`retrieval_summary.json`."
)

doc.add_heading("2. Task 1: Tokenization and FAQ Chatbot", level=1)
doc.add_paragraph(
    "Whitespace splitting preserves punctuation attached to tokens. The Unicode "
    "word-like regular expression extracts letter/number runs, drops punctuation, "
    "and splits contractions; it is not a complete linguistic or multilingual "
    "tokenizer. Model subwords are vocabulary-specific and can change with the "
    "model/tokenizer revision."
)
add_table(
    ["Input category", "Input", "Whitespace count", "Word-like count", "Observed distinction"],
    [
        ("Punctuation", "AI, search!", 2, 2, "Whitespace retains commas/exclamation marks."),
        ("Contraction", "I can't log in.", 4, 5, "Regex splits can't into can and t."),
        ("Email", "help@example.com", 1, 3, "Regex splits the address at punctuation."),
        ("Identifier/version", "CS4944 version 2.1", 3, 4, "Regex splits decimal punctuation; identifier remains one word."),
        ("Empty", "empty string", 0, 0, "Both token lists are empty."),
        ("Urdu", "یہ ایک مثال ہے", 4, 4, "Unicode letters are found; this is not proof of Urdu linguistic tokenization."),
    ],
)
doc.add_paragraph(
    "Normalization risk: removing punctuation or changing case can corrupt "
    "case-sensitive identifiers, endpoints, decimals, or negation. The original "
    "source is preserved separately from search representations."
)
doc.add_heading("Model subword observation", level=2)
token_output_path = ROOT / "task1_model_tokens_output.txt"
if token_output_path.exists():
    add_code_block(token_output_path.read_text(encoding="utf-8")[-3500:])
else:
    doc.add_paragraph("Model token output was not captured; rerun task1_tokens.py --model.")

doc.add_heading("FAQ chatbot transcript and behavior", level=2)
faq_path = ROOT / "faq_chatbot_output.txt"
if faq_path.exists():
    add_code_block(faq_path.read_text(encoding="utf-8")[-4000:])
faq_check_path = ROOT / "task1_faq_check_output.txt"
if faq_check_path.exists():
    doc.add_paragraph("Automated FAQ behavior checks:")
    add_code_block(faq_check_path.read_text(encoding="utf-8")[-2500:])
doc.add_paragraph(
    "Only an exact canonical FAQ question returns its stored answer, with source. "
    "A paraphrase shows candidate questions and asks the user to confirm/rephrase; "
    "an empty query asks for input, and a zero-overlap unsupported TF-IDF query "
    "uses the help-desk fallback. Similarity is not treated as proof of answerability."
)

doc.add_heading("3. Task 2: Chunking and Source Metadata", level=1)
doc.add_paragraph(
    "All strategies use the same six documents and 40 whitespace-word maximum. "
    "Fixed-window overlap is measured in whitespace tokens. Sentence-aware packing "
    "keeps whole sentences together up to 40 words and uses a non-overlapping "
    "word-window fallback for a sentence longer than the budget. Every chunk stores "
    "document ID, chunk ID, source name, and character start/end; tests verify "
    "`chunk_text == source[start:end]`."
)

chunk_rows = []
chunk_coverage = {}
for strategy in ("0", "10", "sentence"):
    chunks = make_chunks(corpus, strategy)
    sizes = [len(item["text"].split()) for item in chunks]
    original_words = sum(len(text.split()) for text in corpus.values())
    emitted_words = sum(sizes)
    covered_docs = {
        item["doc"]
        for item in queries
        if item["doc"] is not None
        and any(
            chunk["doc"] == item["doc"] and item["evidence"] in chunk["text"]
            for chunk in chunks
        )
    }
    chunk_coverage[strategy] = covered_docs
    chunk_rows.append(
        (
            strategy,
            len(chunks),
            min(sizes),
            "{:.1f}".format(sum(sizes) / len(sizes)),
            max(sizes),
            emitted_words - original_words,
            "{}/{}".format(len(covered_docs), len(corpus) - 1),
        )
    )
add_table(
    ["Strategy", "Chunks", "Min words", "Mean words", "Max words", "Repeated words", "Evidence docs covered"],
    chunk_rows,
)
doc.add_paragraph(
    "The archived contractor guide has no answerable label; the evidence coverage "
    "denominator above is the five current answer-bearing documents. The no-overlap "
    "windows place each evidence clause across a fixed boundary in this controlled "
    "corpus; overlap 10 and sentence-aware packing preserve the full labeled clause. "
    "Overlap improves evidence co-location here but emits duplicate text, requiring "
    "more storage/encoding and potentially redundant top results."
)
doc.add_paragraph(
    "Boundary tests cover empty text, a short document, invalid overlap, and a "
    "95-word sentence that falls back into 40/40/15-word chunks. The simple "
    "punctuation-based sentence splitter can mis-handle abbreviations and is not "
    "a topic-based splitter."
)
chunk_output = ROOT / "task2_chunk_audit_output.txt"
if chunk_output.exists():
    add_code_block(chunk_output.read_text(encoding="utf-8"))

doc.add_heading("4. Task 3: Controlled Retrieval Evaluation", level=1)
doc.add_paragraph(
    "The same corpus and labeled queries are held constant across all six "
    "configurations: word windows with overlap 0 and 10, sentence-aware packing, "
    "each evaluated with TF-IDF and real sentence embeddings. Four answerable "
    "queries are used for development and four answerable queries for held-out "
    "testing; the two unanswerable queries are reported separately and excluded "
    "from Hit@3/MRR@3. Model input lengths include special tokens and were checked "
    "against the encoder limit before encoding."
)
config_rows = []
for key, value in summary["configurations"].items():
    dev = value["metrics"]["dev"]
    test = value["metrics"]["test"]
    config_rows.append(
        (
            key + (" (selected)" if key == summary["selected_config"] else ""),
            value["chunk_count"],
            f3(dev["hit_at_3"]),
            f3(dev["mrr_at_3"]),
            f3(test["hit_at_3"]),
            f3(test["mrr_at_3"]),
            "{:.4f}/{:.4f}/{:.4f}".format(
                value["index_seconds"],
                value["query_encode_seconds"],
                value["search_seconds"],
            ),
        )
    )
add_table(
    ["Configuration", "Chunks", "Dev Hit@3", "Dev MRR@3", "Test Hit@3", "Test MRR@3", "Index/query-encode/search sec"],
    config_rows,
)
doc.add_paragraph(
    "Hit@3 is the share of answerable queries with a complete relevant chunk in "
    "the first three. MRR@3 averages the reciprocal rank of the first such chunk, "
    "or zero if it is absent. The selected configuration is chosen using "
    "development Hit@3, then development MRR@3, then fewer chunks; test results "
    "are not used to select or retune it. Search timings measure score-matrix "
    "calculation after indexing; model loading is reported separately."
)
selected = summary["configurations"][summary["selected_config"]]
doc.add_paragraph(
    "Selection: {} ({}), chosen from development results. Held-out test Hit@3={} "
    "and MRR@3={}. This small synthetic dataset supports a reproducible class "
    "exercise, not a general claim about the best chunking or retrieval method.".format(
        summary["selected_strategy"],
        summary["selected_backend"],
        f3(selected["metrics"]["test"]["hit_at_3"]),
        f3(selected["metrics"]["test"]["mrr_at_3"]),
    )
)

doc.add_heading("Selected configuration: held-out top-three evidence", level=2)
selected_rows = [
    row
    for row in retrieval_rows
    if row["strategy"] == summary["selected_strategy"]
    and row["backend"] == summary["selected_backend"]
    and row["split"] == "test"
]
top_rows = []
for row in selected_rows:
    top_rows.append(
        (
            row["query"],
            row["rank"],
            row["chunk_id"],
            "{}:{}-{}".format(row["source"], row["start"], row["end"]),
            row["score"],
            row["relevant"],
            row["text"][:180],
        )
    )
add_table(
    ["Query", "Rank", "Chunk ID", "Source offset", "Score", "Relevant", "Retrieved excerpt"],
    top_rows,
)
doc.add_paragraph(
    "The full top-three ranked text, score, chunk ID, source and offsets for every "
    "query/configuration are preserved in retrieval_log.csv."
)

doc.add_heading("5. Observed Failures and Edge-Case Analysis", level=1)
failures = []
for query in [item for item in queries if item["doc"] is None]:
    candidates = [
        row
        for row in retrieval_rows
        if row["strategy"] == summary["selected_strategy"]
        and row["backend"] == summary["selected_backend"]
        and row["query"] == query["query"]
        and row["rank"] == "1"
    ]
    if candidates:
        row = candidates[0]
        failures.append(
            (
                "Unanswerable query",
                query["query"],
                "{} [{}:{}]: {}".format(
                    row["chunk_id"], row["start"], row["end"], row["text"][:150]
                ),
                "The ranker returns the best available text even though no labeled "
                "answer exists. Show it only as a candidate; keep confirmation and "
                "human fallback rather than inventing a universal score cutoff.",
            )
        )

boundary_candidates = [
    row
    for row in retrieval_rows
    if row["strategy"] == "0"
    and row["backend"] == "tfidf"
    and row["answerable"] == "True"
    and row["relevant"] == "False"
    and row["rank"] == "1"
]
if boundary_candidates:
    row = boundary_candidates[0]
    failures.append(
        (
            "Evidence split by window",
            row["query"],
            "{} [{}:{}]: {}".format(
                row["chunk_id"], row["start"], row["end"], row["text"][:150]
            ),
            "The top fixed window does not contain the full labeled clause, even "
            "when it has lexical overlap. Inspect neighboring windows and use "
            "overlap or sentence-aware packing when the complete condition matters.",
        )
    )

doc.add_paragraph(
    "The following examples are drawn from actual CSV results; the unanswerable "
    "items have no relevant evidence by design."
)
if failures:
    add_table(
        ["Case", "Query", "Retrieved evidence (actual)", "Cause and practical improvement"],
        failures[:4],
    )
else:
    doc.add_paragraph(
        "No failure rows were available for the automatic table; consult the "
        "retrieval CSV and chunk audit for actual observed misses."
    )

doc.add_heading("6. Chatbot Behavior and Transcript", level=1)
doc.add_paragraph(
    "The FAQ bot gives a stored response only for an exact canonical question. "
    "Paraphrases return suggestions. The document chatbot uses the development-"
    "selected splitter/backend, displays up to three candidate passages with "
    "source offsets, and requires a user selection before showing text. Empty "
    "input and invalid selections fall back; an unanswerable query may still rank "
    "unrelated passages and is never automatically asserted as an answer."
)
transcript = ROOT / "chatbot_transcript.txt"
if transcript.exists():
    add_code_block(transcript.read_text(encoding="utf-8")[-5000:])

doc.add_heading("7. Limitations, Reflection, and Responsible Practice", level=1)
doc.add_paragraph(
    "Limitations: the corpus is small and synthetic; model results depend on the "
    "encoder revision; English examples do not establish Urdu quality; the simple "
    "sentence splitter is abbreviation-sensitive; overlap duplicates content; "
    "similarity scores are not probabilities; and retrieval does not verify "
    "policy currency, authority, completeness, or truth. Metadata filtering in "
    "the guided examples is not an access-control mechanism."
)
for question, response in [
    ("What did you learn today?", "Whitespace, regex and model tokenizers produce different units; boundaries and complete evidence affect retrieval."),
    ("How will you apply this in a real AI system?", "I would retain source IDs/offsets, compare a baseline and embeddings, audit model limits, and require human review for policy-like content."),
    ("What failed or surprised you?", "No-overlap chunks can split the condition and exception; semantic ranking can still return a candidate for an unanswerable query."),
    ("What would you do differently next time?", "I would grow the labeled dataset, test more languages and versions, and keep a larger untouched evaluation set."),
]:
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(question + " ")
    run.bold = True
    paragraph.add_run(response)
doc.add_paragraph(
    "Responsible practice: use synthetic/public data; remove credentials and "
    "personal information; preserve document wording and version identity; label "
    "evidence before inspecting rankings; report failures honestly; and treat a "
    "retrieved passage as evidence to inspect, not an authoritative decision."
)

doc.add_heading("8. Viva-Ready Design Notes", level=1)
for question, answer in [
    ("Why can embeddings retrieve paraphrases?", "The encoder maps related language to vectors that may be close in cosine space, even with few shared words."),
    ("Is cosine similarity a confidence score?", "No. It ranks candidates and does not establish truth or answerability."),
    ("Why retain character offsets?", "They let a result be traced back to the exact original source substring."),
    ("Why use a held-out test split?", "It reduces the risk of selecting a configuration based on the same queries used to report final performance."),
    ("Why does overlap cost more?", "It duplicates text across chunks, increasing storage and encoding work and possibly producing redundant hits."),
]:
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(question + " ")
    run.bold = True
    paragraph.add_run(answer)

doc.add_heading("9. References", level=1)
doc.add_paragraph(
    "Course-provided CS4944/CAI601400 Artificial Intelligence Lab Manual, Lab 6 "
    "(Tasks 1-3 and Technical References). Synthetic corpus and query labels were "
    "created for this exercise. Sentence Transformers semantic search guide: "
    "https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html"
)
doc.add_paragraph(
    "Encoder model card: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2. "
    "The implementation uses the model's actual tokenizer/encoder; embeddings are "
    "not hand-invented."
)

doc.save(ROOT / "Lab6_Report.docx")
print("Lab 6 report created from retrieval_summary.json and retrieval_log.csv.")
