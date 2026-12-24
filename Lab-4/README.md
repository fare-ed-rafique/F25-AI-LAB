# Lab 4: Informed Search - Heuristics and A*

This lab audits a heuristic and compares A* with a zero-heuristic UCS run on the same weighted graph.

## Requirements

- Python 3.8 or newer
- `python-docx` to regenerate the Word report (`pip install python-docx`)

## Files

- `lab4_astar_audit.py` — A*/UCS search, priority-queue trace, heuristic audit, and overestimate experiment.
- `test_lab4.py` — focused correctness and edge-case tests.
- `create_report.py` — generates `Lab4_Report.docx`.
- `Lab4_Report.docx` — report with the manual audit, frontier trace, comparison, and reflection.
- `lab4_astar_output.txt` — captured reproducible console output.

## Run

From the repository root:

```bash
python Lab-4/lab4_astar_audit.py
python -m unittest discover -s Lab-4 -p "test_*.py" -v
```

To regenerate the Word report:

```bash
cd Lab-4
python create_report.py
```

## Graph and results

The directed edges (travel-time units) are `S-A:1`, `S-B:4`, `A-C:2`, `B-G:5`, and `C-G:3`. The supplied heuristic is `S:5, A:4, B:4, C:2, G:0`; true remaining costs are `S:6, A:5, B:5, C:3, G:0`. Every heuristic value is admissible and every edge passes the consistency check.

With stable insertion-order tie-breaking, A* processes `S,A,C,G`, returns `S -> A -> C -> G` at cost 6, and expands three nodes (goal processing is logged, not counted as expansion). UCS processes `S,A,C,B,G`, returns the same cost-6 path, and expands four nodes. In both runs, stale queue entries are ignored.

Changing only `h(C)` from 2 to 10 makes it exceed C's true remaining cost of 3. A* then returns `S -> B -> G` at cost 9, expanding `S,A,B`. This is a counterexample to assuming optimality with an inadmissible heuristic; other overestimates might happen not to change a particular result.
