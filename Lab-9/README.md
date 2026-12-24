# Lab 9: Machine Learning Data Gathering and Loading

This lab uses the UCI Wine Quality dataset, which is different from the instructor's House Data demonstration. It is a public, licensed tabular prediction dataset; the bundled CSV and script make the exercise reproducible without a Kaggle account. No model is trained.

## Dataset and attribution

- Dataset: [UCI Wine Quality](https://archive.ics.uci.edu/dataset/186/wine+quality)
- Direct CSV: `https://archive.ics.uci.edu/static/public/186/data.csv`
- License: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Citation: Cortez, P., Cerdeira, A., Almeida, F., Matos, T., & Reis, J. (2009). *Wine Quality*. UCI Machine Learning Repository. https://doi.org/10.24432/C56S3T.

## Setup and run

Use Python 3.11 or newer (`pandas==3.1.2` is tested with Python 3.13.14). Install the requirements, then run from the repository root:

```powershell
python -m pip install -r Lab-9/requirements.txt
python Lab-9/lab9_data_loading.py
python Lab-9/create_report.py
```

The script loads the bundled `wine_quality.csv`. If the file is absent, it downloads the public UCI CSV. Use `--download` to fetch it again or `--csv PATH` to inspect another local CSV.

The program prints `head()`, `tail()`, `shape`, and `columns`. The suggested regression target is `quality`; candidate features are the other 12 columns, including `color`. No prediction model is fitted.

```powershell
python -m unittest discover -s Lab-9 -p "test_*.py" -v
```

See `lab9_output.txt` for the captured inspection, and `Lab9_Report.docx` for the target/features note, reflection, edge-case check, and viva explanation.
