"""Generate the Lab 9 report from the loaded dataset and captured output."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor

from lab9_data_loading import (
    DATASET_LICENSE,
    DATASET_PAGE,
    TARGET_COLUMN,
    describe_prediction_task,
    load_dataset,
)


ROOT = Path(__file__).parent
frame = load_dataset()
summary = describe_prediction_task(frame)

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
subtitle = doc.add_paragraph("LAB REPORT - 09")
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
topic = doc.add_paragraph("Machine Learning: Data Gathering and Data Loading")
topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph("Course: CAI601400 - Artificial Intelligence Lab")
doc.add_paragraph("Student: Fareed Rafique")
doc.add_paragraph("Roll Number: SU92-BSSEM-F24-070")
doc.add_paragraph("Semester: Fall 2026")
doc.add_page_break()

doc.add_heading("1. Objective and Machine Learning Overview", level=1)
doc.add_paragraph(
    "The objective is to choose a prediction dataset other than the instructor's "
    "House Data demonstration, gather/load its CSV into pandas, inspect records "
    "and columns, and identify a possible target and candidate input features. "
    "This is a data-loading exercise only; no model is trained."
)
add_table(
    ["Learning type", "What it learns", "Introductory task example"],
    [
        ("Supervised classification", "A mapping from examples to category labels.", "Predict a wine-quality category."),
        ("Supervised regression", "A mapping from examples to numeric values.", "Predict the numeric quality score selected here."),
        ("Unsupervised learning", "Structure in data without a supplied target.", "Group similar measurements."),
        ("Reinforcement learning", "Actions from reward/feedback in an environment.", "Learn a sequence of actions by trial and reward."),
    ],
)
doc.add_paragraph(
    "Machine learning is a part of AI that uses examples to learn patterns. "
    "The current program only gathers and inspects data: it does not fit, "
    "evaluate, or save a model."
)

doc.add_heading("2. Dataset Source and Responsible Use", level=1)
doc.add_paragraph(
    "Dataset: UCI Wine Quality (the combined red and white wine CSV), selected "
    "instead of the instructor's House Data example. The UCI direct CSV is "
    "bundled for reproducibility. The repository page identifies a CC BY 4.0 "
    "license; attribution is retained below."
)
add_table(
    ["Item", "Observed value"],
    [
        ("Source page", DATASET_PAGE),
        ("Direct CSV URL", "https://archive.ics.uci.edu/static/public/186/data.csv"),
        ("License", DATASET_LICENSE),
        ("Rows", summary["shape"][0]),
        ("Columns", summary["shape"][1]),
        ("File", "wine_quality.csv"),
    ],
)
doc.add_paragraph(
    "The dataset consists of wine physicochemical measurements and a sensory "
    "quality score. No personal data is included in the documented variables. "
    "Users should preserve the citation and license when sharing adapted data."
)

doc.add_heading("3. DataFrame Loading and Inspection", level=1)
doc.add_paragraph(
    "`pandas.read_csv()` loads the local CSV into a labeled two-dimensional "
    "DataFrame. `head()` previews the first five rows; `tail()` previews the "
    "last five. `shape` is (rows, columns), and `columns` lists the field names."
)
output_path = ROOT / "lab9_output.txt"
if output_path.exists():
    add_code_block(output_path.read_text(encoding="utf-8-sig")[-10000:])
else:
    doc.add_paragraph("Run lab9_data_loading.py to create lab9_output.txt.")

doc.add_heading("4. Prediction Target and Candidate Features", level=1)
doc.add_paragraph(
    "Suggested task: supervised regression with `quality` as the numeric target "
    "(the UCI documentation gives scores from 0 to 10). Candidate features are "
    "the remaining dataset columns; they are inputs, not verified causes of "
    "quality. `color` is categorical, while the physicochemical measurements "
    "are numeric. A future modeling task would need a separate train/test plan "
    "and appropriate preprocessing, but none is performed here."
)
add_table(
    ["Role", "Column names"],
    [
        ("Target", TARGET_COLUMN),
        ("Candidate features", ", ".join(summary["features"])),
    ],
)

doc.add_heading("5. Edge Cases and Verification", level=1)
add_table(
    ["Check", "Expected behavior"],
    [
        ("Missing CSV path", "Raise FileNotFoundError with a clear download instruction."),
        ("Empty CSV/DataFrame", "Reject the empty data instead of reporting a plausible shape."),
        ("Missing target column", "Raise ValueError explaining that the prediction target is absent."),
        ("Duplicate columns", "Reject ambiguous field names before selecting a target."),
        ("Loaded dataset", "Verify target exists, features exclude target, and previews/shape/columns print."),
    ],
)
doc.add_paragraph(
    "The unit tests exercise the bundled file, shape and target/features split, "
    "plus missing-file, empty-data, and missing-target cases. They validate "
    "loading only; they do not train a model."
)

doc.add_heading("6. Reflection and Viva Notes", level=1)
for question, response in [
    ("What did you learn today?", "A DataFrame organizes examples as rows and variables as columns; a prediction task separates inputs from a target."),
    ("How will you apply this in a real AI system?", "I would inspect provenance, license, missingness, target meaning, and feature availability before modeling."),
    ("What failed or surprised you?", "The combined UCI file includes a categorical color field in addition to the documented measurements and quality score."),
    ("What would you do differently next time?", "I would confirm the intended prediction setting, examine data quality and leakage, then design a justified evaluation split before training."),
]:
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(question + " ")
    run.bold = True
    paragraph.add_run(response)

doc.add_paragraph(
    "Viva: AI is the broad field; ML learns patterns from examples. Features are "
    "candidate inputs and the target is the value being predicted. Regression "
    "predicts a numeric value, classification predicts a category, unsupervised "
    "learning has no target label, and reinforcement learning uses reward signals."
)

doc.add_heading("7. Attribution", level=1)
doc.add_paragraph(
    "Cortez, P., Cerdeira, A., Almeida, F., Matos, T., & Reis, J. (2009). "
    "Wine Quality [Dataset]. UCI Machine Learning Repository. "
    "https://doi.org/10.24432/C56S3T. Licensed under CC BY 4.0. "
    "No model or derived predictions are included in this lab."
)

doc.save(ROOT / "Lab9_Report.docx")
print("Lab 9 report created: Lab9_Report.docx")
