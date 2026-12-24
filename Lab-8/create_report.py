"""Generate the Lab 8 mid-term practice report."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor

from campus_guide import CAMPUS_MAP, SERVICES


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


title = doc.add_heading("ARTIFICIAL INTELLIGENCE LAB", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle = doc.add_paragraph("LAB REPORT - 08")
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
topic = doc.add_paragraph("Mid-Term Preparation: Integrated Student Campus Guide")
topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph("Course: CAI601400 - Artificial Intelligence Lab")
doc.add_paragraph("Student: Fareed Rafique")
doc.add_paragraph("Roll Number: SU92-BSSEM-F24-070")
doc.add_paragraph("Semester: Fall 2026")
doc.add_page_break()

doc.add_heading("1. Problem and Design", level=1)
doc.add_paragraph(
    "The Student Campus Guide accepts a short request, normalizes and tokenizes "
    "the text, matches service keywords stored in a dictionary, searches the "
    "campus map with BFS, and prints a shortest route plus a short response. "
    "Unrecognized queries receive a safe fallback without running search."
)
doc.add_paragraph(
    "Planning predictions: 'I need help with the library' should select Library "
    "and route directly from Helpdesk; 'Where is the registration office?' "
    "should select Registration and route through Student Center to Registrar."
)

doc.add_heading("2. PEAS Specification", level=1)
add_table(
    ["PEAS component", "Student Campus Guide"],
    [
        ("Performance measure", "Correct service selection, a shortest valid route, readable explanation, safe fallback, and no claim of official policy."),
        ("Environment", "A student using the CLI and the predefined campus-map data."),
        ("Actuators", "Printed tokens, selected service, matched keywords, BFS trace, route, response, or fallback."),
        ("Sensors", "The typed request and the static keyword/map data provided to the program."),
    ],
)

doc.add_heading("3. Environment Classification", level=1)
add_table(
    ["Property", "Assumption", "Explanation"],
    [
        ("Observability", "Partially observable", "The program observes only the words typed; it does not know the student's full context or current service availability."),
        ("Transition model", "Deterministic in this exercise", "Fixed input, dictionary order, and graph produce the same result."),
        ("Real campus", "Potentially changing", "Actual locations, hours, and procedures can change and are not queried by this static program."),
        ("Agent type", "Single-agent information guide", "There is no strategic opponent; adversarial search is not needed."),
    ],
)

doc.add_heading("4. Keyword Dictionary and Campus Map", level=1)
service_rows = [
    (
        name,
        ", ".join(sorted(details["keywords"])),
        details["location"],
        details["response"],
    )
    for name, details in SERVICES.items()
]
add_table(
    ["Service", "Example keywords", "Destination", "Response purpose"],
    service_rows,
)
graph_rows = [
    (location, ", ".join(neighbors) if neighbors else "(no connections)")
    for location, neighbors in CAMPUS_MAP.items()
]
add_table(["Campus node", "Adjacent nodes"], graph_rows)
doc.add_paragraph(
    "The map contains six nodes: Helpdesk, Student Center, Registrar, Library, "
    "IT Office, and Finance Office. The five service destinations all have a "
    "route from Helpdesk. BFS is suitable because edges are unweighted; it "
    "minimizes the number of edges. Neighbor order is fixed, so equal-length "
    "alternatives are resolved consistently."
)

doc.add_heading("5. BFS and Query Processing", level=1)
doc.add_paragraph(
    "The tokenizer applies Unicode NFKC normalization, case-folding, and a "
    "word-like regular expression that removes punctuation. Matching compares "
    "the resulting token set to each dictionary entry's keyword set. If several "
    "services match, dictionary insertion order selects the first. BFS records "
    "expanded nodes and parent links, then reconstructs a shortest path."
)
doc.add_paragraph(
    "Example trace for registration: tokens include 'registration'; the "
    "Registration rule selects Registrar; BFS expands Helpdesk, then its "
    "neighbors, and returns Helpdesk -> Student Center -> Registrar."
)

doc.add_heading("6. Captured Results", level=1)
output_path = ROOT / "lab8_output.txt"
if output_path.exists():
    add_code_block(output_path.read_text(encoding="utf-8-sig")[-8500:])
else:
    doc.add_paragraph("Run the sample requests to create lab8_output.txt.")

doc.add_heading("7. Concepts Revisited from Labs 1-7", level=1)
add_table(
    ["Lab", "Concept", "Application here"],
    [
        ("Lab 1", "Symbolic versus data-driven AI", "Explicit dictionary keyword rules are symbolic and interpretable; no learned model is used."),
        ("Lab 2", "Agents, PEAS, and environment", "PEAS and environment assumptions describe the request-processing agent."),
        ("Lab 3", "Uninformed search", "BFS finds a shortest route in the unweighted campus graph."),
        ("Lab 4", "A* and heuristic search", "A* could be considered if edges had costs and a valid heuristic; this map uses equal-cost edges."),
        ("Lab 5", "Minimax and alpha-beta", "Not applied: route finding has no opponent or game tree."),
        ("Lab 6", "Tokenization and text retrieval", "Basic normalization/tokenization is used; there is no embedding-based retrieval or generated answer."),
        ("Lab 7", "Integrated helpdesk practical", "The same overall pattern—query, service classification, graph route, response—is practiced with the dictionary structure required here."),
    ],
)

doc.add_heading("8. Tests, Limitations, and Academic Integrity", level=1)
doc.add_paragraph(
    "The tests cover case and punctuation normalization, Unicode compatibility "
    "normalization, five recognized services, competing keyword matches, unknown "
    "and empty requests, shortest-route validity, an isolated graph, and invalid "
    "locations/edges. The captured output contains three recognized requests and "
    "one unknown request."
)
doc.add_paragraph(
    "Limitations: a synonym absent from the dictionary may not match; the first "
    "matching service wins for ambiguous requests; BFS minimizes hops rather "
    "than travel time or accessibility; and the map and responses are static "
    "examples, not verified campus information. Students should explain and "
    "modify the design themselves and acknowledge permitted assistance or "
    "references according to course rules."
)

doc.add_heading("9. Mid-Term Revision Checklist", level=1)
for item in [
    "I can describe the agent with PEAS and classify its simplified environment.",
    "I can normalize a query and explain keyword-rule matching.",
    "I can trace BFS using a queue, visited/parent records, and route reconstruction.",
    "I can verify that each route uses graph edges and has minimum hop count.",
    "I can explain why an unknown request should trigger a fallback.",
    "I can distinguish this rule-based system from a learned or embedding-based system.",
    "I can identify limitations and avoid presenting the response as official advice.",
]:
    doc.add_paragraph("[ ] " + item)

doc.add_heading("10. Reflection", level=1)
for question, response in [
    ("Which previous lab topic was easiest to apply?", "The explicit keyword rules and BFS each have small, observable steps that are easy to trace."),
    ("Which part required the most debugging?", "Checking that normalization, dictionary matching, and graph destination names agree."),
    ("What would you improve before the mid-term?", "Practice explaining the PEAS table aloud and test additional ambiguous and unrecognized inputs."),
]:
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(question + " ")
    run.bold = True
    paragraph.add_run(response)

doc.add_heading("11. Reference", level=1)
doc.add_paragraph(
    "CS4944/CAI601400 Artificial Intelligence Lab Manual, Lab 8, "
    "'Mid-Term Preparation - Integrated Practical' and '8.1 Mid-Term Integrated "
    "Practice' (course-provided PDF). The example campus map and request cases "
    "are synthetic."
)

doc.save(ROOT / "Lab8_Report.docx")
print("Lab 8 report created: Lab8_Report.docx")
