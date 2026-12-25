# Lab 10: Machine Learning - EDA and Pre-Processing

This lab continues Lab 9 with the **same UCI Wine Quality CSV** and the same
prediction target, numeric `quality`. The original file remains unchanged at
`Lab-9/wine_quality.csv`; all outputs below are generated separately in this
folder. No model is trained.

## Dataset and attribution

- Dataset: [UCI Wine Quality](https://archive.ics.uci.edu/dataset/186/wine+quality)
- License: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Citation: Cortez, P., Cerdeira, A., Almeida, F., Matos, T., & Reis, J. (2009).
  *Wine Quality*. UCI Machine Learning Repository.
  https://doi.org/10.24432/C56S3T.

## Setup and run

From the repository root:

```powershell
python -m pip install -r Lab-10/requirements.txt
python Lab-10/lab10_eda_preprocessing.py
python -m unittest discover -s Lab-10 -p "test_*.py" -v
```

The script prints the dataset shape, columns, `info()`, descriptive statistics,
missing-value counts, duplicate count, categorical value counts, and target
distribution. It also creates:

- `eda_summary.txt` - captured EDA evidence.
- `quality_distribution.png` - histogram of the `quality` target.
- `wine_quality_processed.csv` - cleaned, encoded dataset with target retained.
- `preprocessing_log.txt` - before/after row counts and reasons for changes.

## Findings and preprocessing decisions

The Lab 9 source has 6,497 rows and 13 columns, 1,177 exact duplicate rows, and
no missing values. Its feature `color` is categorical (`red`/`white`) while
`quality` is an integer target. The script removes exact duplicates because the
complete records are identical, verifies the target is made of whole numbers,
and one-hot encodes `color` into integer indicator columns. If feature values
are missing, numeric features use their median and categorical features use
their mode; rows with a missing target are removed rather than inventing a
label. No other values or outliers are altered.

Expected output: 5,320 cleaned rows, 14 columns (including `quality` and two
encoded `color` features). Feature/target separation is documented and the
target remains in the processed CSV for the next lab.

## Interpretation, check, and viva

The target scores range from 3 to 9, with scores 5 and 6 most frequent; score 9
occurs only five times. This histogram shows an imbalanced target distribution,
so a future model should not be judged by a single aggregate score alone. It
does not establish that any feature causes a quality score.

One edge-case check is tested explicitly: rows without a target are dropped
instead of filling the target with a guessed value. The tests also exercise
median/mode imputation for missing features and confirm that exact duplicates
are removed before encoding.

**Viva:** EDA showed 6,497 original records, 1,177 exact duplicates, no missing
values, numeric wine measurements and a categorical `color` feature. I removed
only identical full rows, kept the `quality` prediction target, and represented
`color` with one-hot indicators so the processed data is numeric. No model was
trained, and I preserved the original Lab 9 CSV.
