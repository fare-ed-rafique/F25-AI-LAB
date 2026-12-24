# Lab 5: Adversarial Search - Minimax and Alpha-Beta Pruning

This lab computes Minimax values for a complete binary game tree, counts terminal utilities evaluated by plain Minimax and alpha-beta, and measures how branch ordering changes pruning.

## Requirements

- Python 3.8 or newer
- `python-docx` to regenerate the report (`pip install python-docx`)

## Files

- `lab5_minimax.py` — Minimax, alpha-beta, trace and branch-order experiment.
- `test_lab5.py` — correctness and leaf-count tests.
- `create_report.py` — generates `Lab5_Report.docx`.
- `Lab5_Report.docx` — manual trace, tree values, comparison and interpretation.
- `lab5_search_output.txt` — captured program output.

## Run

From the repository root:

```bash
python Lab-5/lab5_minimax.py
python -m unittest discover -s Lab-5 -p "test_*.py" -v
```

To regenerate the report:

```bash
cd Lab-5
python create_report.py
```

## Results and assumptions

The manual's supplied utilities are `[3, 5, 2, 9, 0, 7]`. Its reference pads this incomplete list with zeros to make eight leaves, so this lab explicitly uses `[3, 5, 2, 9, 0, 7, 0, 0]`. The complete tree evaluates to root value 5; the left root action has value 5 and the right action has value 0.

With the original left-to-right order, alpha-beta evaluates all eight leaves. This is a valid result: alpha-beta can prune fewer or no leaves for some orderings. Swapping the two children with utilities 2 and 9 within their MAX node preserves all Minimax node values, but enables a cutoff; alpha-beta then evaluates seven leaves while plain Minimax still evaluates eight. The root decision remains the left action.
