"""Generate the Lab 5 report using python-docx."""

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
subtitle = doc.add_paragraph("LAB REPORT - 05")
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
topic = doc.add_paragraph("Adversarial Search: Minimax and Alpha-Beta Pruning")
topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph("Course: CAI601400 - Artificial Intelligence Lab")
doc.add_paragraph("Student: Fareed Rafique")
doc.add_paragraph("Roll Number: SU92-BSSEM-F24-070")
doc.add_paragraph("Semester: Fall 2026")
doc.add_page_break()

doc.add_heading("1. Objective and Game-Tree Formulation", level=1)
doc.add_paragraph(
    "The objective is to compute a best move in a two-player, zero-sum, "
    "alternating game tree where terminal utility values are known. MAX chooses "
    "the largest outcome; MIN assumes an optimal opponent and chooses the smallest."
)
add_table(
    ["Tree depth", "Role", "Meaning"],
    [
        ("0", "MAX", "Root chooses between left and right moves."),
        ("1", "MIN", "Opponent chooses the least favorable child for MAX."),
        ("2", "MAX", "MAX chooses the better terminal outcome in each pair."),
        ("3", "Terminal", "Utility scores; no further move."),
    ],
)
doc.add_paragraph(
    "The manual supplies six terminal scores `[3, 5, 2, 9, 0, 7]`, although its "
    "reference algorithm requires a complete binary tree. Following its stated "
    "padding rule, this report appends two zeros, producing leaves "
    "`[3, 5, 2, 9, 0, 7, 0, 0]`. Padding with utility 0 is an explicit assumption "
    "and affects the rightmost branch value."
)

doc.add_heading("2. Manual Minimax Trace", level=1)
add_table(
    ["Node", "Role", "Children", "Value"],
    [
        ("MAX node 3", "MAX", "max(3,5)", 5),
        ("MAX node 4", "MAX", "max(2,9)", 9),
        ("MAX node 5", "MAX", "max(0,7)", 7),
        ("MAX node 6", "MAX", "max(0,0)", 0),
        ("MIN node 1 (left)", "MIN", "min(5,9)", 5),
        ("MIN node 2 (right)", "MIN", "min(7,0)", 0),
        ("Root", "MAX", "max(5,0)", 5),
    ],
)
doc.add_paragraph(
    "The root value is 5. The left move leads to a MIN value of 5; the right move "
    "leads to a MIN value of 0. MAX therefore chooses the left root action. The "
    "left-to-right traversal evaluates leaves 3, 5, 2, 9, 0, 7, 0, 0."
)

doc.add_heading("3. Leaf Counts and Alpha-Beta Bounds", level=1)
doc.add_paragraph(
    "A leaf is counted only when its terminal utility is read. Alpha is the best "
    "value MAX can already guarantee along the path; beta is the best (lowest) "
    "upper bound MIN can enforce. When alpha >= beta, remaining children cannot "
    "change the ancestor's decision and are skipped."
)
add_table(
    ["Ordering", "Minimax value", "Minimax leaves", "Alpha-beta value", "Alpha-beta leaves", "Pruned leaves"],
    [
        ("Original [3,5,2,9,0,7,0,0]", 5, 8, 5, 8, 0),
        ("Reordered [3,5,9,2,0,7,0,0]", 5, 8, 5, 7, 1),
    ],
)
doc.add_paragraph(
    "The original order produces no cutoff, so alpha-beta evaluates all eight "
    "leaves. After the left MIN node's first child establishes beta=5, the next "
    "MAX node sees utility 9 first. Its alpha becomes 9, meeting/exceeding beta, "
    "so its remaining utility 2 is pruned. The node's exact value remains 9, its "
    "parent still returns 5, and the root decision is unchanged."
)

doc.add_heading("4. Branch Reordering Experiment", level=1)
doc.add_paragraph(
    "Only the order of the two terminal branches with utilities 2 and 9 in one "
    "MAX node is changed. The utility multiset, tree shape, MAX/MIN roles and all "
    "other branches remain identical. This is a move-ordering experiment, not a "
    "change to terminal scores."
)
add_table(
    ["Run", "MAX pair values (left to right)", "Root child values", "Root value/action"],
    [
        ("Original", "[5, 9, 7, 0]", "[5, 0]", "5 / left"),
        ("Reordered", "[5, 9, 7, 0]", "[5, 0]", "5 / left"),
    ],
)
doc.add_paragraph(
    "The internal MAX node still computes max(9,2)=9 after reordering. The root "
    "and both MIN node values are unchanged. Alpha-beta work changes from 8 to 7 "
    "evaluated leaves; plain Minimax still evaluates all 8."
)

doc.add_heading("5. Edge Cases and Failure Analysis", level=1)
add_table(
    ["Case", "Input", "Observed behavior"],
    [
        ("Single terminal", "One utility [42], depth 0", "Both algorithms return 42 after one leaf evaluation."),
        ("Incomplete leaf list", "Six utilities", "Pad with two zeros as explicitly assumed, then evaluate a complete tree."),
        ("No pruning", "Original utility order", "Alpha-beta evaluates all eight leaves; correctness is preserved."),
        ("Invalid tree length", "Three leaves at target depth 1", "Raises ValueError instead of silently indexing an incomplete tree."),
    ],
)
doc.add_paragraph(
    "Failure/limitation: padding an incomplete game tree with zero can change the "
    "game value if zero is not a valid neutral terminal utility. Here, zero padding "
    "follows the manual's reference code, but an actual game should define missing "
    "states or terminal values explicitly. A better design would model the real "
    "tree structure instead of inventing leaves."
)

doc.add_heading("6. Comparison and Complexity Notes", level=1)
add_table(
    ["Algorithm", "Result", "Leaves examined", "Behavior"],
    [
        ("Minimax, original ordering", "Value 5, left action", 8, "Evaluates every terminal utility."),
        ("Alpha-beta, original ordering", "Value 5, left action", 8, "Same answer; no cutoff for this ordering."),
        ("Alpha-beta, reordered", "Value 5, left action", 7, "Skips one leaf while preserving result."),
    ],
)
doc.add_paragraph(
    "Alpha-beta pruning preserves the Minimax value for the same tree and ordering. "
    "Its efficiency depends on move ordering: promising MAX moves and restrictive "
    "MIN moves considered early can tighten bounds sooner. The measured reduction "
    "is small on this tree and should not be generalized to all game trees."
)

doc.add_heading("7. Reflection and Responsible Practice", level=1)
doc.add_paragraph(
    "I learned to evaluate a game tree bottom-up and to interpret alpha and beta as "
    "bounds that make some branches irrelevant. I can apply pruning to reduce "
    "search in turn-based decision systems. I was surprised that the supplied "
    "ordering yields no pruning, while a small reordering skips one leaf. Next "
    "time, I would test a larger tree and compare multiple move orders. Responsible "
    "practice means showing the utilities, padding assumption, traversal order, "
    "and actual leaf counts so others can reproduce the decision."
)

doc.add_heading("8. Viva-Ready Design Notes", level=1)
for question, answer in [
    ("Why does MIN choose a minimum?", "It models an opponent who minimizes the MAX player's outcome."),
    ("Does alpha-beta change the root result?", "No; it skips branches that cannot change Minimax decisions."),
    ("What does alpha represent?", "The best lower bound MAX can guarantee so far."),
    ("What does beta represent?", "The best upper bound MIN can enforce so far."),
    ("Why does ordering matter?", "Earlier strong bounds can trigger cutoffs sooner."),
    ("Why did the original order prune nothing?", "Its explored values never made alpha >= beta before the remaining leaves were reached."),
]:
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(question + " ")
    run.bold = True
    paragraph.add_run(answer)

doc.add_heading("9. Reference", level=1)
doc.add_paragraph(
    "CS4944/CAI601400 Artificial Intelligence Lab Manual, Lab 5, Sections 5.1-5.2 "
    "and Lab Tasks 1-3 (course-provided PDF). Utilities and zero-padding follow "
    "the supplied manual example."
)

doc.save("Lab5_Report.docx")
print("Lab 5 Report created successfully: Lab5_Report.docx")
