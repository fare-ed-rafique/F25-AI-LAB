"""Generate the Lab 4 report with python-docx."""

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
subtitle = doc.add_paragraph("LAB REPORT - 04")
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
topic = doc.add_paragraph("Informed Search: Heuristics and A*")
topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph("Course: CAI601400 - Artificial Intelligence Lab")
doc.add_paragraph("Student: Fareed Rafique")
doc.add_paragraph("Roll Number: SU92-BSSEM-F24-070")
doc.add_paragraph("Semester: Fall 2026")
doc.add_page_break()

doc.add_heading("1. Objective and Problem Formulation", level=1)
doc.add_paragraph(
    "The objective is to use A* to find a low-cost route between campus buildings "
    "and compare its measured expansion behavior with uniform-cost search (UCS). "
    "The graph uses abstract travel-time units; heuristic values use the same units "
    "and are not measured straight-line campus distances."
)
add_table(
    ["Element", "Definition"],
    [
        ("States", "Buildings S, A, B, C, and G."),
        ("Start / goal", "S / G."),
        ("Actions", "Traverse a directed weighted edge to a neighboring building."),
        ("Path cost g(n)", "Sum of travel-time edge costs from S to n."),
        ("Heuristic h(n)", "Estimated remaining travel-time cost to G."),
        ("Priority f(n)", "g(n) + h(n)."),
    ],
)
add_table(
    ["Edge", "Cost"],
    [("S -> A", 1), ("S -> B", 4), ("A -> C", 2), ("B -> G", 5), ("C -> G", 3)],
)

doc.add_heading("2. Manual Heuristic Audit and Frontier Trace", level=1)
doc.add_paragraph(
    "The supplied heuristic is h(S)=5, h(A)=4, h(B)=4, h(C)=2, h(G)=0. "
    "The two complete routes cost S-A-C-G = 1+2+3 = 6 and S-B-G = 4+5 = 9. "
    "Thus the exact remaining costs are S:6, A:5, B:5, C:3, G:0. Each heuristic "
    "is at most its true remaining cost, so it is admissible on this instance."
)
add_table(
    ["Edge", "Consistency check h(u) <= cost(u,v)+h(v)", "Result"],
    [
        ("S -> A", "5 <= 1+4 = 5", "Pass"),
        ("S -> B", "5 <= 4+4 = 8", "Pass"),
        ("A -> C", "4 <= 2+2 = 4", "Pass"),
        ("B -> G", "4 <= 5+0 = 5", "Pass"),
        ("C -> G", "2 <= 3+0 = 3", "Pass"),
    ],
)
doc.add_paragraph(
    "Frontier entries below are shown as node(g,h,f), ordered by next selection. "
    "The queue uses stable insertion-order tie-breaking. Since the successor order "
    "from S is A then B, A is selected first when both have f=5."
)
add_table(
    ["Expansion", "Selected (g,h,f)", "Arithmetic", "Frontier afterward"],
    [
        ("1", "S (0,5,5)", "g=0; f=0+5=5", "A(1,4,5), B(4,4,8)"),
        ("2", "A (1,4,5)", "g=0+1=1; f=1+4=5", "C(3,2,5), B(4,4,8)"),
        ("3", "C (3,2,5)", "g=1+2=3; f=3+2=5", "G(6,0,6), B(4,4,8)"),
    ],
)
doc.add_paragraph(
    "After expanding C, the newly generated G has g=3+3=6, h=0, f=6. B remains "
    "at g=4, h=4, f=8, so G is selected next and the goal is reached."
)

doc.add_heading("3. A* and UCS Comparison", level=1)
doc.add_paragraph(
    "UCS is the same priority-queue search with h=0 for every state. Expansion "
    "means that a non-goal node's successors are examined. The goal is included in "
    "the processed trace but excluded from the expansion count. Stale queue entries "
    "are discarded before processing."
)
add_table(
    ["Run", "Processed trace", "Expanded nodes", "Path", "Cost", "Independent sum"],
    [
        ("A* supplied h", "S, A, C, G", "S, A, C (3)", "S-A-C-G", "6", "1+2+3=6"),
        ("UCS (h=0)", "S, A, C, B, G", "S, A, C, B (4)", "S-A-C-G", "6", "1+2+3=6"),
    ],
)
doc.add_paragraph(
    "On this graph, A* expands one fewer node than UCS (3 versus 4) and returns "
    "the same optimal cost. This is a measured result for this instance, not a "
    "general guarantee that A* always expands fewer nodes."
)

doc.add_heading("4. Overestimate Experiment", level=1)
doc.add_paragraph(
    "Only h(C) changes: the original value 2 is replaced by 10. C's true remaining "
    "cost is 3, so 10 overestimates it and violates admissibility. All graph edges, "
    "endpoints, and other heuristic values remain unchanged."
)
add_table(
    ["Run", "Processed trace", "Expanded count", "Returned path", "Cost"],
    [
        ("Original admissible h", "S, A, C, G", "3", "S-A-C-G", "6"),
        ("Overestimate h(C)=10", "S, A, B, G", "3", "S-B-G", "9"),
    ],
)
doc.add_paragraph(
    "After S and A, B has f=4+4=8 while C has f=3+10=13. A* therefore expands "
    "B, then selects its goal candidate at cost 9 before C. The returned route is "
    "suboptimal. This demonstrates that an overestimating heuristic can remove the "
    "optimality guarantee; an overestimate that does not alter one run's answer "
    "would not prove that heuristic safe."
)

doc.add_heading("5. Edge Cases, Testing, and Failure Analysis", level=1)
add_table(
    ["Case", "Input", "Observed behavior"],
    [
        ("Start equals goal", "Search from S to S", "Returns path [S], cost 0; no node expansion."),
        ("Unreachable goal", "S->A, with G isolated", "Processes S,A and returns no path."),
        ("Stale entry", "S->A cost 5; S->B cost 1; B->A cost 1", "Keeps improved A cost 2; ignores obsolete A cost 5."),
        ("Negative cost", "Edge S->G cost -1", "Raises ValueError; algorithm requires nonnegative costs."),
        ("Missing heuristic", "A graph node omitted from h", "Raises ValueError before search."),
    ],
)
doc.add_paragraph(
    "The principal failure investigation is the h(C)=10 run: the algorithm chooses "
    "the more expensive route because the underestimated priority of the alternative "
    "route is lost. A practical improvement is to audit admissibility and "
    "consistency against known costs on small test graphs and keep all quantities "
    "in compatible units."
)

doc.add_heading("6. Comparison and Limitations", level=1)
add_table(
    ["Method", "Priority", "Result here", "Optimality note"],
    [
        ("A* with supplied h", "g+h", "Cost 6; 3 expansions", "Optimal with this admissible/consistent h."),
        ("UCS", "g (equivalent to h=0)", "Cost 6; 4 expansions", "Optimal with nonnegative costs."),
        ("A* with overestimate", "g+h, h(C)=10", "Cost 9; 3 expansions", "No optimality guarantee."),
    ],
)
doc.add_paragraph(
    "The graph is a small directed example with abstract costs, and its expansion "
    "counts depend on the fixed successor order and stable tie-breaking. The "
    "heuristic audit establishes quality only for this graph. The implementation "
    "rejects negative edge costs and missing or negative heuristic values."
)

doc.add_heading("7. Reflection and Responsible Practice", level=1)
doc.add_paragraph(
    "I learned how g, h, and f jointly guide A*, and that setting h to zero gives "
    "the UCS control. I can apply this to route planning when estimates use the "
    "same units as route costs. The overestimate experiment surprised me because "
    "it changed the answer even though only one heuristic value changed. Next time, "
    "I would test more graph shapes and tie cases. Responsible practice requires "
    "reporting measured traces, stating units and assumptions, and not claiming "
    "that one small efficiency result applies to every graph."
)

doc.add_heading("8. Viva-Ready Design Notes", level=1)
for question, answer in [
    ("What does f(n) represent?", "The known cost g(n) plus estimated remaining cost h(n)."),
    ("What happens when h is zero?", "A* prioritizes only g, becoming uniform-cost search."),
    ("Why is the supplied heuristic admissible here?", "Every h value is no greater than the exact remaining cost computed from the graph."),
    ("What does consistency require?", "For every edge u->v, h(u) <= cost(u,v)+h(v)."),
    ("Why are stale entries ignored?", "A cheaper route may be found after a worse queue entry was inserted."),
    ("Why can h(C)=10 break optimality?", "It delays the optimal route's continuation until after the cost-9 goal is selected."),
]:
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(question + " ")
    run.bold = True
    paragraph.add_run(answer)

doc.add_heading("9. Reference", level=1)
doc.add_paragraph(
    "CS4944/CAI601400 Artificial Intelligence Lab Manual, Lab 4, Sections 4.1-4.7 "
    "and Lab Tasks 1-3 (course-provided PDF). The graph, heuristic and controlled "
    "overestimate experiment use the manual's supplied values."
)

doc.save("Lab4_Report.docx")
print("Lab 4 Report created successfully: Lab4_Report.docx")
