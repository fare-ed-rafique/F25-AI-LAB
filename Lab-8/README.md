# Lab 8: Student Campus Guide

This mid-term practice combines query normalization, dictionary-based keyword rules, a campus graph, BFS route finding, PEAS, and safe handling of unclear input. The assistant gives general directions only; it is not an official campus directory or policy source.

## Run

From the repository root:

```powershell
python Lab-8/campus_guide.py "I need help with the library"
python Lab-8/campus_guide.py "Where is the registration office?"
python Lab-8/campus_guide.py "My campus wifi login does not work"
python Lab-8/campus_guide.py "What is the best pizza in town?"
```

Omit the request to use interactive mode and type `exit` to stop.

## Design and test

`SERVICES` is a dictionary containing each service's keywords, graph destination, and response. `CAMPUS_MAP` has six nodes and connects the Helpdesk to five services. BFS reports a shortest path and expansion order. Service matching follows dictionary insertion order when a query has multiple categories.

The PEAS table, environment assumptions, graph, expected predictions, Labs 1-7 mapping, captured outputs, and mid-term checklist are in `Lab8_Report.docx`.

```powershell
python -m unittest discover -s Lab-8 -p "test_*.py" -v
python Lab-8/create_report.py
```

The guide and its tests use only the Python standard library. The report generator requires `python-docx`.
