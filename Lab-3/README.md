# Lab 3: Uninformed Search

This lab implements and compares breadth-first search (BFS), depth-first search (DFS), depth-limited search (DLS), iterative deepening DFS (IDDFS), and uniform-cost search (UCS).

## Requirements

- Python 3.8 or newer
- `python-docx` to regenerate the Word report (`pip install python-docx`)

## Files

- `lab3_search.py` — BFS/DFS and original-graph frontier traces.
- `lab3_depth_search.py` — DLS and IDDFS, including `FOUND`, `CUTOFF`, and `FAILURE`.
- `lab3_ucs.py` — weighted graph, BFS/UCS comparison, and independent path-cost summation.
- `test_lab3.py` — focused edge-case and result tests.
- `create_report.py` — creates `Lab3_Report.docx`.
- `Lab3_Report.docx` — practical report.
- `lab3_search_output.txt`, `lab3_depth_search_output.txt`, `lab3_ucs_output.txt` — captured program output.

## Run

From the repository root:

```bash
python Lab-3/lab3_search.py
python Lab-3/lab3_depth_search.py
python Lab-3/lab3_ucs.py
python -m unittest discover -s Lab-3 -p "test_*.py" -v
```

To regenerate the report, install `python-docx`, then run:

```bash
cd Lab-3
python create_report.py
```

## Problem definition and results

The original directed graph is `A:[B,C]`, `B:[D,E]`, `C:[F]`, `D:[]`, `E:[G]`, `F:[]`, `G:[]`. Successor order is fixed as listed; `A` is the initial state, `G` is the goal, and depth counts edges. BFS and DFS both return `A -> B -> E -> G`, but BFS processes `A,B,C,D,E,F,G` while DFS processes `A,B,D,E,G`. The DFS stack receives successors in reverse list order so the first-listed successor is popped first.

DLS returns `CUTOFF` at limits 1 and 2, and `FOUND` at limits 3 and 4. IDDFS restarts from depth 0 for each run, uses a fresh path-local cycle check at each limit, and finds the goal at depth 3.

The weighted extension retains the original corridors and adds `C -> G`. Edge costs are `A-B:1`, `A-C:6`, `B-D:2`, `B-E:1`, `C-F:3`, `C-G:6`, and `E-G:1`. Thus BFS selects the two-hop route `A -> C -> G` at cost 12, while UCS selects `A -> B -> E -> G` at cost 3. The manual supplies these route costs but not a full numeric value for every edge; this documented assignment realizes its specified comparison. All costs are nonnegative.
