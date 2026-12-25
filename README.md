# Artificial Intelligence Lab

This repository contains my Artificial Intelligence Lab tasks, Python programs, experiments, and lab reports.

## Student Information

- **Name:** Fareed Rafique
- **Roll Number:** SU92-BSSEM-F24-070
- **Course:** Artificial Intelligence Lab
- **Course Code:** CAI601400
- **Semester:** Fall 2026

## Repository Structure

```text
F25-AI-LAB/
│
├── Lab-1/
│   ├── lab1_compare.py
│   ├── lab1_rules.py
│   ├── create_report.py
│   └── Lab1_Report.docx
│
├── Lab-2/
│   ├── lab2_percepts.py
│   ├── lab2_model.py
│   ├── lab2_check.py
│   ├── create_report.py
│   └── Lab2_Report.docx
│
├── Lab-3/
│   ├── lab3_search.py
│   ├── lab3_depth_search.py
│   ├── lab3_ucs.py
│   ├── test_lab3.py
│   ├── create_report.py
│   └── Lab3_Report.docx
│
├── Lab-4/
│   ├── lab4_astar_audit.py
│   ├── test_lab4.py
│   ├── create_report.py
│   └── Lab4_Report.docx
│
├── Lab-5/
│   ├── lab5_minimax.py
│   ├── test_lab5.py
│   ├── create_report.py
│   └── Lab5_Report.docx
│
├── Lab-6/
│   ├── lab6_search.py
│   ├── task1_tokens.py
│   ├── task2_chunks.py
│   ├── task3_retrieval.py
│   ├── corpus.json
│   ├── queries.json
│   ├── requirements.txt
│   └── Lab6_Report.docx
│
├── Lab-7/
│   ├── lab7_helpdesk.py
│   ├── test_lab7.py
│   ├── create_report.py
│   ├── Lab7_Report.docx
│   └── lab7_output.txt
│
├── Lab-8/
│   ├── campus_guide.py
│   ├── test_campus_guide.py
│   ├── create_report.py
│   ├── Lab8_Report.docx
│   └── lab8_output.txt
│
├── Lab-9/
│   ├── lab9_data_loading.py
│   ├── test_lab9.py
│   ├── requirements.txt
│   ├── wine_quality.csv
│   └── Lab9_Report.docx
│
├── Lab-10/
│   ├── lab10_eda_preprocessing.py
│   ├── test_lab10.py
│   ├── wine_quality_processed.csv
│   ├── quality_distribution.png
│   └── README.md
│
└── README.md
```

## Lab 1: Introduction to AI & Paradigms

### Tasks

1. AI History Timeline
2. Rule-Based Decision System
3. Turing Test vs General Intelligence
4. Symbolic vs Probability-Based AI Comparison

### Technologies Used

- Python 3
- Visual Studio Code
- Git and GitHub
- Python-docx

### Installation

Install the required Python library:

```bash
pip install python-docx
```

### How to Run

Open the Lab-1 folder in the terminal.

Run the first program:

```bash
python lab1_compare.py
```

Run the second program:

```bash
python lab1_rules.py
```

Generate the Word report:

```bash
python create_report.py
```

## Purpose

The purpose of this repository is to practice Artificial Intelligence concepts, implement Python programs, understand AI paradigms, and maintain lab work using GitHub.

## Author

Fareed Rafique

# AI Lab 2 – Intelligent Agents & PEAS Framework

**Course:** CAI601400 – Artificial Intelligence<br>
**Student:** Fareed Rafique

## Overview
This lab focuses on Intelligent Agents, the PEAS Framework, Environment Classification, and Stateful Agents.

## Lab Tasks

### Task 1: PEAS Framework
Created PEAS specifications for:
- Delivery Robot
- LLM-Based Student Support Agent

### Task 2: Environment Classification
Classified the environments based on:
- Observability
- Determinism
- Real environment vs. simplified simulator

### Task 3: Stateful Classroom Agent
Developed a classroom agent that:
- Monitors classroom temperature.
- Checks room occupancy.
- Selects an appropriate operating mode.
- Remembers its previous mode.
- Avoids sending repeated commands when the mode has not changed.

## Project Structure

```text
F25-AI-LAB/
│
├── Lab-2/
│   ├── lab2_percepts.py
│   ├── lab2_model.py
│   ├── lab2_check.py
│   ├── create_report.py
│   └── Lab2_Report.docx
│
└── README.md
```

## Requirements
- Python 3
- Visual Studio Code (optional)

## How to Run

Open the terminal in the repository folder and run:

```bash
cd Lab-2
python lab2_percepts.py
python lab2_model.py
python lab2_check.py
```

To generate the report:

```bash
python create_report.py
```

## Testing
The classroom agent was tested with different temperatures and occupancy conditions, including repeated percepts and changes in operating mode.

## Conclusion
This lab helped in understanding intelligent agents, PEAS specifications, environment properties, and the difference between simple reflex and stateful agents.

# AI Lab 3 – Uninformed Search

## Overview

This lab implements BFS, DFS, DLS, IDDFS, and UCS on a directed emergency-exit graph. It includes reproducible traces, edge-case tests, captured console output, and a Word report.

## Project Structure

```text
Lab-3/
├── lab3_search.py
├── lab3_depth_search.py
├── lab3_ucs.py
├── test_lab3.py
├── create_report.py
├── Lab3_Report.docx
└── lab3_*_output.txt
```

## How to Run

From the repository root:

```bash
python Lab-3/lab3_search.py
python Lab-3/lab3_depth_search.py
python Lab-3/lab3_ucs.py
python -m unittest discover -s Lab-3 -p "test_*.py" -v
```

To regenerate the Word report, install `python-docx` and run:

```bash
cd Lab-3
python create_report.py
```

The weighted extension adds `C -> G` and documents all weights in the Lab-3 README/report. These weights produce BFS route cost 12 and UCS route cost 3, as specified in the manual.

# AI Lab 4 – Informed Search: Heuristics & A*

## Overview

This lab implements A* search, audits heuristic admissibility and consistency, compares A* with a zero-heuristic UCS run, and demonstrates the effect of an overestimating heuristic.

## Project Structure

```text
Lab-4/
├── lab4_astar_audit.py
├── test_lab4.py
├── create_report.py
├── Lab4_Report.docx
└── lab4_astar_output.txt
```

## How to Run

From the repository root:

```bash
python Lab-4/lab4_astar_audit.py
python -m unittest discover -s Lab-4 -p "test_*.py" -v
```

To regenerate the Word report, install `python-docx` and run:

```bash
cd Lab-4
python create_report.py
```

The report includes the manual frontier calculations, heuristic audit, measured A*/UCS expansions, independent path-cost sums, edge-case tests, and the `h(C)=10` overestimate experiment.

# AI Lab 5 – Adversarial Search: Minimax & Alpha-Beta Pruning

## Overview

This lab evaluates the supplied game tree with Minimax and alpha-beta, counts evaluated leaves, and compares original and reordered branches.

## Project Structure

```text
Lab-5/
├── lab5_minimax.py
├── test_lab5.py
├── create_report.py
├── Lab5_Report.docx
└── lab5_search_output.txt
```

## How to Run

From the repository root:

```bash
python Lab-5/lab5_minimax.py
python -m unittest discover -s Lab-5 -p "test_*.py" -v
```

To regenerate the Word report, install `python-docx` and run:

```bash
cd Lab-5
python create_report.py
```

The manual's six terminal scores are padded with two zeros, as in its reference solution. The report documents that assumption, the Minimax trace, leaf counts, edge cases, and how reordering enables pruning without changing the root decision.

# AI Lab 6 – NLP Fundamentals: Tokenization, Embeddings & Text Chunking

## Overview

Lab 6 builds a traceable text-retrieval pipeline using tokenization comparisons, real pretrained sentence embeddings, TF-IDF, source-aware chunking, and a held-out retrieval evaluation. The included documents are synthetic teaching data.

## Setup and commands

From `Lab-6`, create a virtual environment and install `requirements.txt`, then follow [Lab-6/README.md](./Lab-6/README.md) for all Task 1, 2, and 3 commands. The first embedding run downloads the public CPU encoder model. Do not upload `.venv` or model caches.

The complete evaluation writes `retrieval_log.csv` and `retrieval_summary.json`; `Lab6_Report.docx` is generated from those actual results. Run the tests with:

```bash
python -m unittest discover -s Lab-6 -p "test*.py" -v
```

# AI Lab 7 – Integrated Campus Helpdesk Assistant

Lab 7 combines text tokenization, transparent keyword rules, PEAS, and BFS pathfinding in a command-line helpdesk assistant. It prints a route and general guidance for recognized topics and a safe fallback for unknown queries. See [Lab-7/README.md](./Lab-7/README.md) for run instructions and the report.

```powershell
python Lab-7/lab7_helpdesk.py "Where can I get help with registration?"
python -m unittest discover -s Lab-7 -p "test_*.py" -v
```

# AI Lab 8 – Mid-Term Student Campus Guide

Lab 8 uses dictionary-based service keywords, basic text normalization, and BFS to route student requests across a small campus map. It includes a PEAS table, Labs 1-7 concept mapping, tests, and an unknown-query fallback. See [Lab-8/README.md](./Lab-8/README.md) for run instructions.

```powershell
python Lab-8/campus_guide.py "I need help with the library"
python -m unittest discover -s Lab-8 -p "test_*.py" -v
```

# AI Lab 9 – Machine Learning Data Loading

Lab 9 uses the licensed UCI Wine Quality dataset (not the House Data demonstration) to practice CSV download/loading, pandas DataFrame inspection, and target/features selection. No model is trained. See [Lab-9/README.md](./Lab-9/README.md) for attribution and run instructions.

```powershell
python -m pip install -r Lab-9/requirements.txt
python Lab-9/lab9_data_loading.py
python -m unittest discover -s Lab-9 -p "test_*.py" -v
```

# AI Lab 10 – Machine Learning EDA and Pre-Processing

Lab 10 continues Lab 9 with the same UCI Wine Quality CSV and `quality` target.
It reports dataset structure and quality, plots the target distribution, removes
exact duplicates, applies documented missing-value strategies, and one-hot
encodes the categorical `color` feature. The raw Lab 9 CSV remains unchanged;
the processed CSV and EDA evidence are saved under `Lab-10/`. No model is
trained. See [Lab-10/README.md](./Lab-10/README.md) for findings and attribution.

```powershell
python -m pip install -r Lab-10/requirements.txt
python Lab-10/lab10_eda_preprocessing.py
python -m unittest discover -s Lab-10 -p "test_*.py" -v
```

# AI Lab 11 – Model Training and Evaluation

Lab 11 trains a reproducible Random Forest regression model on the processed
wine-quality data from Lab 10. It holds out 20% for testing, reports MAE, MSE,
RMSE, and R-squared, saves the model and test predictions, and verifies that
reloading the model reproduces the predictions. See [Lab-11/README.md](./Lab-11/README.md)
for metrics, run instructions, and viva notes.

```powershell
python -m pip install -r Lab-11/requirements.txt
python Lab-11/lab11_model_evaluation.py
python -m unittest discover -s Lab-11 -p "test_*.py" -v
```

# AI Lab 12 – Flask Web Application

Lab 12 deploys the Lab 11 Random Forest regression model in a Flask
single-page app. The page collects all 13 features, maps the chosen wine color
to the model's one-hot columns, validates input, and displays a prediction
estimate. See [Lab-12/README.md](./Lab-12/README.md) for setup and evidence.

```powershell
python -m pip install -r Lab-12/requirements.txt
python Lab-12/app.py
python -m unittest discover -s Lab-12 -p "test_*.py" -v
```

# AI Lab 13 – Titanic Machine Learning Revision

Lab 13 revises the end-to-end machine-learning workflow on the Titanic
dataset. It performs EDA and leakage-safe preprocessing, compares Logistic
Regression, Decision Tree, Random Forest, and SVM on the same stratified split,
saves the highest-accuracy pipeline, and provides a Flask application.
See [Lab-13/README.md](./Lab-13/README.md) for the actual results and evidence.

```powershell
python -m pip install -r Lab-13/requirements.txt
python Lab-13/lab13_titanic_ml.py
python -m unittest discover -s Lab-13 -p "test_*.py" -v
python Lab-13/app.py
```
