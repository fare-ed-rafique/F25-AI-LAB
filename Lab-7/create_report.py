"""Generate the integrated Lab 7 report from the implementation and transcript."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor

from lab7_helpdesk import KEYWORD_RULES, SUPPORT_GRAPH


ROOT = Path(__file__).parent
doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.65)
section.bottom_margin = Inches(0.65)
section.left_margin = Inches(0.7)
section.right_margin = Inches(0.7)
doc.styles["Normal"].font.name = "Arial"
doc.styles["Normal"].font.size = Pt(9)
for style_name in ("Heading 1", "Heading 2", "Heading 3"):
    doc.styles[style_name].font.name = "Arial"
    doc.styles[style_name].font.color.rgb = RGBColor(128, 39, 114)


def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = str(header)
        for run in table.rows[0].cells[index].paragraphs[0].runs:
            run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cells[index].text = str(value)
    doc.add_paragraph()


def add_code_block(text):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(7)


title = doc.add_heading("ARTIFICIAL INTELLIGENCE LAB", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle = doc.add_paragraph("LAB REPORT - 07")
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
topic = doc.add_paragraph("Revision of Labs 1-6: Campus Helpdesk Assistant")
topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph("Course: CAI601400 - Artificial Intelligence Lab")
doc.add_paragraph("Student: Fareed Rafique")
doc.add_paragraph("Roll Number: SU92-BSSEM-F24-070")
doc.add_paragraph("Semester: Fall 2026")
doc.add_page_break()

doc.add_heading("1. Objective and Problem", level=1)
doc.add_paragraph(
    "The practical integrates a small command-line campus helpdesk assistant. "
    "It receives a student query, cleans and tokenizes it, uses transparent "
    "keyword rules to identify a service, searches an unweighted support graph "
    "with breadth-first search, and prints the route and general guidance. "
    "Unmatched input receives a safe fallback rather than an invented answer."
)
doc.add_paragraph(
    "Before coding, a student can predict the destination and shortest route for "
    "a sample query. The execution trace can then be compared with that prediction."
)

doc.add_heading("2. PEAS Specification", level=1)
add_table(
    ["PEAS element", "Campus helpdesk assistant"],
    [
        ("Performance measure", "Correctly route recognizable queries; find a shortest path; show a useful fallback; avoid claiming official authority."),
        ("Environment", "A command-line user and a small, static map of campus support locations."),
        ("Actuators", "Print cleaned tokens, matched service, BFS expansion, route, guidance, or fallback."),
        ("Sensors", "The text query entered by the student and the fixed support graph/rules."),
    ],
)

doc.add_heading("3. Environment Assumptions", level=1)
add_table(
    ["Property", "Model assumption", "Reason"],
    [
        ("Observability", "Partially observable", "The program sees only the typed query; it does not know the student's full situation, eligibility, or current university procedures."),
        ("Transition", "Deterministic in the model", "The same query, ordered rules, and graph produce the same selected destination and BFS route."),
        ("Real-world variation", "Potentially stochastic/dynamic", "Actual service hours, policies, and availability may change and are not represented in this static exercise."),
        ("Agents", "Single-agent routing", "There is no strategic opponent; minimax/alpha-beta is not appropriate for this routing task."),
    ],
)
doc.add_paragraph(
    "These are assumptions about the simplified program, not claims about the real campus."
)

doc.add_heading("4. Support Graph and BFS", level=1)
graph_rows = [
    (location, ", ".join(neighbors) if neighbors else "(no outgoing edges)")
    for location, neighbors in SUPPORT_GRAPH.items()
]
add_table(["Location", "Adjacent locations"], graph_rows)
doc.add_paragraph(
    "The graph has six locations and connects the Helpdesk to five service "
    "destinations. It is unweighted, so BFS returns a path with the fewest edges. "
    "Neighbor order is explicit and stable; when two paths have equal length, "
    "the search returns the first one encountered."
)
doc.add_paragraph(
    "Example trace: for a tuition query, the rules select Financial Aid. BFS "
    "starts at Helpdesk, explores its neighbors in the declared order, then "
    "reaches Student Services and Financial Aid. The printed route is "
    "Helpdesk -> Student Services -> Financial Aid."
)

doc.add_heading("5. Tokenization and Rule-Based Classification", level=1)
doc.add_paragraph(
    "The tokenizer case-folds text and extracts Unicode letter/number sequences, "
    "discarding punctuation. It is a simple word-like tokenizer, not a linguistic "
    "or semantic model. The ordered rules match any keyword in a category; the "
    "first matching category wins, making ambiguous matches predictable."
)
rule_rows = [
    (destination, ", ".join(sorted(keywords)), response)
    for destination, keywords, response in KEYWORD_RULES
]
add_table(["Destination", "Example keywords", "General guidance"], rule_rows)
doc.add_paragraph(
    "This approach is transparent and easy to test, but synonyms not listed in "
    "the rules may be missed, and a query mentioning multiple topics is resolved "
    "by rule order rather than deeper intent analysis."
)

doc.add_heading("6. Captured Program Output", level=1)
output_path = ROOT / "lab7_output.txt"
if output_path.exists():
    add_code_block(output_path.read_text(encoding="utf-8-sig")[-9000:])
else:
    doc.add_paragraph("Run the sample queries to create lab7_output.txt.")

doc.add_heading("7. Mapping to Labs 1-6", level=1)
add_table(
    ["Earlier lab", "Concept", "Use in Lab 7"],
    [
        ("Lab 1", "Symbolic/rule-based AI", "Explicit keyword-to-service rules make the classification explainable; there is no trained data-driven classifier."),
        ("Lab 2", "Intelligent agents and PEAS", "The PEAS table identifies inputs, environment, actions, and success criteria."),
        ("Lab 3", "Uninformed search", "BFS finds a shortest path in the unweighted support graph and exposes its expansion order."),
        ("Lab 4", "Informed search", "A* is an alternative for weighted graphs with a suitable heuristic; this simple unweighted graph needs no heuristic."),
        ("Lab 5", "Adversarial search", "Minimax is intentionally not used because helpdesk routing has no competing player or game tree."),
        ("Lab 6", "NLP and retrieval", "Text is cleaned and tokenized before keyword matching; unlike Lab 6 retrieval, no embeddings or learned ranking are needed."),
    ],
)

doc.add_heading("8. Tests, Limitations, and Responsible Use", level=1)
doc.add_paragraph(
    "Tests cover punctuation/case normalization, five service categories, "
    "empty and unknown queries, deterministic rule priority, shortest valid "
    "paths, start-equals-goal behavior, disconnected graphs, and invalid nodes "
    "or edges. The unknown-query output is included in the captured transcript."
)
doc.add_paragraph(
    "Limitations: the graph and keyword list are hand-authored; query intent is "
    "not inferred beyond exact token membership; the route minimizes hop count "
    "rather than travel time or accessibility; and the program has no current "
    "university directory or policy data. It offers general routing guidance only. "
    "Students should verify procedures with the appropriate official office."
)

doc.add_heading("9. Reflection", level=1)
for question, response in [
    ("What did you learn today?", "A small integrated agent can combine a PEAS model, explicit rules, tokenization, and graph search while keeping each decision traceable."),
    ("How will you apply this in a real AI system?", "I would maintain an approved service directory, validate routes and accessibility, and connect only to reviewed sources."),
    ("What failed or surprised you?", "Unlisted wording can produce the safe fallback, while ambiguous keywords are decided by the documented rule order."),
    ("What would you do differently next time?", "I would test more paraphrases and languages, add maintained service metadata, and evaluate with real user-approved examples."),
]:
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(question + " ")
    run.bold = True
    paragraph.add_run(response)

doc.add_heading("10. References", level=1)
doc.add_paragraph(
    "CS4944/CAI601400 Artificial Intelligence Lab Manual, Lab 7, "
    "'Revision of Labs 1-6' and 'Integrated Revision Task' (course-provided PDF). "
    "The graph, keyword rules, and test queries in this implementation are "
    "original synthetic teaching examples."
)

doc.save(ROOT / "Lab7_Report.docx")
print("Lab 7 report created: Lab7_Report.docx")
