"""Generate the Lab 3 Word report using python-docx."""

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.65)
section.bottom_margin = Inches(0.65)
section.left_margin = Inches(0.7)
section.right_margin = Inches(0.7)
doc.styles["Normal"].font.name = "Arial"
doc.styles["Normal"].font.size = Pt(10)
for name in ("Heading 1", "Heading 2", "Heading 3"):
    doc.styles[name].font.name = "Arial"
    doc.styles[name].font.color.rgb = RGBColor(128, 39, 114)


def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, value in enumerate(headers):
        table.rows[0].cells[index].text = value
        for run in table.rows[0].cells[index].paragraphs[0].runs:
            run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cells[index].text = str(value)
    doc.add_paragraph()


title = doc.add_heading("ARTIFICIAL INTELLIGENCE LAB", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle = doc.add_paragraph("LAB REPORT - 03")
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
topic = doc.add_paragraph("Uninformed Search: BFS, DFS, DLS, IDDFS and UCS")
topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph("Course: CAI601400 - Artificial Intelligence Lab")
doc.add_paragraph("Student: Fareed Rafique")
doc.add_paragraph("Roll Number: SU92-BSSEM-F24-070")
doc.add_paragraph("Semester: Fall 2026")
doc.add_page_break()

doc.add_heading("1. Objective and State-Space Formulation", level=1)
doc.add_paragraph(
    "The objective is to apply uninformed search to an emergency-exit graph, "
    "report actual processing order and compare routes by hop count and travel cost."
)
add_table(
    ["Element", "Definition"],
    [
        ("States", "Locations A through G in the directed building map."),
        ("Initial state", "A."),
        ("Actions/successors", "Move along a directed corridor in the fixed successor-list order."),
        ("Goal test", "The current location is G."),
        ("Path cost", "Number of edges for the unweighted graph; sum of edge weights for UCS."),
    ],
)
doc.add_paragraph(
    "The original graph is A:[B,C], B:[D,E], C:[F], D:[], E:[G], F:[], G:[]. "
    "Depth counts edges, so A is at depth 0."
)

doc.add_heading("2. BFS and DFS Manual Frontier Traces", level=1)
doc.add_paragraph(
    "Each row records the node removed and processed, followed by the remaining "
    "frontier in next-to-process order. The goal is processed before the search stops."
)
add_table(
    ["Step", "BFS processed", "Queue after step", "DFS processed", "Stack after step (top first)"],
    [
        ("1", "A", "[B, C]", "A", "[B, C]"),
        ("2", "B", "[C, D, E]", "B", "[D, E, C]"),
        ("3", "C", "[D, E, F]", "D", "[E, C]"),
        ("4", "D", "[E, F]", "E", "[G, C]"),
        ("5", "E", "[F, G]", "G (goal)", "[C]"),
        ("6", "F", "[G]", "-", "-"),
        ("7", "G (goal)", "[]", "-", "-"),
    ],
)
doc.add_paragraph("BFS path: A -> B -> E -> G. BFS processed order: A, B, C, D, E, F, G.")
doc.add_paragraph("DFS path: A -> B -> E -> G. DFS processed order: A, B, D, E, G.")
doc.add_paragraph(
    "The DFS implementation pushes each node's successors in reverse order. "
    "Since the stack is last-in/first-out, this makes the first listed successor "
    "the next processed node. The paths happen to match, but the visit orders differ."
)

doc.add_heading("3. DLS and IDDFS", level=1)
doc.add_paragraph(
    "DLS checks the goal before its depth bound. At the bound it returns CUTOFF "
    "only when at least one successor remains beyond the current path; otherwise "
    "the branch is exhausted and returns FAILURE. The cycle check is path-local."
)
add_table(
    ["DLS limit", "Status", "Path", "Processed order"],
    [
        ("1", "CUTOFF", "Not found", "A, B, C"),
        ("2", "CUTOFF", "Not found", "A, B, D, E, C, F"),
        ("3", "FOUND", "A -> B -> E -> G", "A, B, D, E, G"),
        ("4", "FOUND", "A -> B -> E -> G", "A, B, D, E, G"),
    ],
)
doc.add_paragraph(
    "IDDFS begins at limit 0 and restarts DLS with a fresh path for each larger "
    "limit. For maximum-depth runs 1 and 2, all attempted limits end in CUTOFF. "
    "Maximum depths 3 and 4 find the path at limit 3; the depth-4 run stops there "
    "instead of doing an unnecessary limit-4 iteration."
)
add_table(
    ["Maximum depth", "Attempted limits", "Final result"],
    [
        ("1", "0, 1", "CUTOFF"),
        ("2", "0, 1, 2", "CUTOFF"),
        ("3", "0, 1, 2, 3", "FOUND at depth 3"),
        ("4", "0, 1, 2, 3", "FOUND at depth 3"),
    ],
)
doc.add_paragraph(
    "Repeated shallow work is the cost of IDDFS: A and other shallow states are "
    "processed again at each new limit. A cycle-only graph A->B->A with an "
    "unreachable goal G and limit 4 terminates with FAILURE after processing A,B; "
    "the path-local check prevents cycling indefinitely."
)

doc.add_heading("4. Weighted Extension and UCS", level=1)
doc.add_paragraph(
    "The manual specifies that the weighted example retains the original corridors, "
    "adds C->G, and yields a two-hop BFS route of cost 12 and a three-hop UCS route "
    "of cost 3. It does not enumerate every individual edge weight. The following "
    "complete assignment is used to reproduce those stated totals:"
)
add_table(
    ["Directed edge", "Cost"],
    [
        ("A -> B", 1), ("A -> C", 6), ("B -> D", 2),
        ("B -> E", 1), ("C -> F", 3), ("C -> G (added)", 6),
        ("E -> G", 1),
    ],
)
doc.add_paragraph(
    "BFS returns A -> C -> G (2 hops, cost 6+6=12). UCS processes "
    "A, B, E, D, G and returns A -> B -> E -> G (3 hops, cost 1+1+1=3). "
    "The path cost was independently recomputed from its edges and equals the UCS "
    "reported cost. D is processed before G because both have accumulated cost 3 "
    "and D entered the priority queue first."
)
doc.add_paragraph(
    "BFS optimizes the number of edges, not their weights. UCS prioritizes the "
    "smallest accumulated cost and is optimal here because all edge costs are "
    "nonnegative. A route with fewer corridors can therefore be more expensive."
)

doc.add_heading("5. Edge Cases and Tests", level=1)
add_table(
    ["Test", "Input", "Observed behavior"],
    [
        ("Start equals goal", "BFS(A,A) on original graph", "Returns [A]; processes A."),
        ("Unreachable goal", "BFS A to isolated G in A->B graph", "Returns no path and terminates."),
        ("Cycle", "A->B, B->A; unreachable G; DLS limit 4", "Returns FAILURE; path-local check prevents looping."),
        ("Insufficient depth", "DLS A to G, limit 2", "Returns CUTOFF, not proof of unreachability."),
        ("Negative cost", "UCS edge A->G with cost -1", "Raises ValueError; UCS requires nonnegative costs."),
    ],
)
doc.add_paragraph(
    "The focused automated tests also verify the original BFS/DFS orders, DLS "
    "limits 1-4, weighted BFS/UCS routes, and independent path-cost sum. The "
    "captured console outputs are included alongside the source files."
)

doc.add_heading("6. Comparison and Limitations", level=1)
add_table(
    ["Strategy", "Complete?", "Optimal?", "Resource/behavior note"],
    [
        ("BFS", "Yes for finite branching", "Yes for equal step costs", "Can use substantial frontier memory."),
        ("DFS", "Not always", "No", "Low memory, but can follow a deep branch."),
        ("DLS", "If limit is sufficient", "No", "Bounded; distinguishes cutoff from exhausted failure."),
        ("IDDFS", "Yes for finite branching", "Yes for equal step costs", "Repeats shallow work; low depth-first memory."),
        ("UCS", "Yes with positive costs", "Yes for nonnegative costs", "Priority queue ordered by accumulated cost."),
    ],
)
doc.add_paragraph(
    "The graph is small, directed, and deterministic; its trace depends on the "
    "stated successor order. The chosen weights are one valid assignment, not a "
    "claim that the source manual specified every edge number. UCS is not suitable "
    "for negative edge costs. The trace count includes processing the goal."
)
doc.add_heading("Failure analysis", level=2)
doc.add_paragraph(
    "A DLS result of CUTOFF at depth 2 may be mistakenly reported as unreachable. "
    "Here, the cause is simply that G is three edges from A, beyond the bound. "
    "The improvement is to distinguish CUTOFF from FAILURE and either increase "
    "the limit or use IDDFS. On the cycle test, path-local checks prevent infinite "
    "revisiting while still permitting a state to be explored by a different path."
)

doc.add_heading("7. Reflection and Responsible Practice", level=1)
doc.add_paragraph(
    "What I learned: the objective matters—fewest steps and least cost are different "
    "criteria. How I can apply it: select BFS for equal-cost shallow routes and UCS "
    "when route costs vary. What surprised me: BFS and UCS choose different exits "
    "in the weighted extension, even though both are uninformed. What I would change: "
    "I would test larger graphs and make route-cost assumptions explicit before "
    "comparing algorithms."
)
doc.add_paragraph(
    "Responsible practice: preserve the declared graph, successor ordering, and "
    "actual output; do not alter traces to fit an expected route. Report the added "
    "corridor and assumed edge weights, include failures and limits, and avoid "
    "claiming a bounded search proves global unreachability."
)

doc.add_heading("8. Viva-Ready Design Notes", level=1)
for question, answer in [
    ("Why is BFS different from UCS here?",
     "BFS minimizes hops; UCS minimizes cumulative edge cost."),
    ("Why reverse successors in DFS?",
     "The stack pops the last inserted item, so reversal preserves listed visit order."),
    ("What does CUTOFF mean?",
     "The depth bound prevented exploring a continuation; it is not the same as failure."),
    ("Why not use a global visited set in IDDFS?",
     "A state reached at a shallow limit may need revisiting at a deeper limit."),
    ("When is UCS valid in this implementation?",
     "For nonnegative edge costs; negative values are rejected."),
]:
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(question + " ")
    run.bold = True
    paragraph.add_run(answer)

doc.add_heading("9. Reference", level=1)
doc.add_paragraph(
    "CS4944/CAI601400 Artificial Intelligence Lab Manual, Lab 3, Sections 3.2-3.8 "
    "and Lab Tasks 1-3 (course-provided PDF). Search implementations and the "
    "documented weighted edge assignment were prepared for this lab submission."
)

doc.save("Lab3_Report.docx")
print("Lab 3 Report created successfully: Lab3_Report.docx")
