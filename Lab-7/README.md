# Lab 7: Integrated Campus Helpdesk Assistant

This lab revises Labs 1-6 in a small rule-based command-line assistant. It tokenizes a query, selects a help topic using explicit keywords, finds a shortest route through a campus-support graph with BFS, and prints general routing guidance. The program does not give official university advice.

## Run

From the repository root, pass a query as an argument:

```powershell
python Lab-7/lab7_helpdesk.py "Where can I get help with registration?"
python Lab-7/lab7_helpdesk.py "How can I reset my campus password?"
python Lab-7/lab7_helpdesk.py "Where can I find books to borrow?"
python Lab-7/lab7_helpdesk.py "What is the best pizza in town?"
```

Omit the query to enter interactive mode. Type `exit` to stop.

## What it demonstrates

- **Query processing:** case-folding, punctuation cleanup, and Unicode word tokenization.
- **Rule-based classification:** ordered keyword rules route to the Registrar, Financial Aid, IT Support, Library, or Student Services.
- **Graph search:** BFS finds a shortest unweighted path from Helpdesk to the selected location and reports the expansion trace.
- **Safe fallback:** unmatched and empty queries receive no guessed destination and suggest rephrasing or contacting the helpdesk.
- **PEAS and environment:** see `Lab7_Report.docx` for the PEAS table, environment assumptions, graph, concept map, tests, and reflection.

The graph has six locations, including the Helpdesk starting point. Its adjacency lists define the edges and stable neighbor order, so equal-length route choices are deterministic.

## Test and report

```powershell
python -m unittest discover -s Lab-7 -p "test_*.py" -v
python Lab-7/create_report.py
```

The assistant and tests use only the Python standard library. The report generator uses `python-docx`.
