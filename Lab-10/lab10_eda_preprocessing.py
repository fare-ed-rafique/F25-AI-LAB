"""Explore and preprocess the Lab 9 UCI Wine Quality prediction dataset."""

import argparse
import csv
import io
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).parent
SOURCE_CSV = ROOT.parent / "Lab-9" / "wine_quality.csv"
TARGET_COLUMN = "quality"
PROCESSED_CSV = ROOT / "wine_quality_processed.csv"
EDA_SUMMARY = ROOT / "eda_summary.txt"
PREPROCESSING_LOG = ROOT / "preprocessing_log.txt"
QUALITY_PLOT = ROOT / "quality_distribution.png"


def load_dataset(csv_path: Path = SOURCE_CSV) -> pd.DataFrame:
    """Load a non-empty CSV with unique headers without changing the source."""
    if not csv_path.is_file():
        raise FileNotFoundError(
            "Lab 9 CSV not found at {}. Keep Lab-9/wine_quality.csv in place.".format(
                csv_path
            )
        )
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream), [])
    if not header:
        raise ValueError("the CSV has no header or data")
    if len(header) != len(set(header)):
        raise ValueError("the CSV contains duplicate column names")
    frame = pd.read_csv(csv_path)
    if frame.empty:
        raise ValueError("the CSV contains no data rows")
    if TARGET_COLUMN not in frame.columns:
        raise ValueError(
            "target column {!r} is missing from the Lab 9 dataset".format(
                TARGET_COLUMN
            )
        )
    return frame


def build_eda_summary(frame: pd.DataFrame) -> str:
    """Return the requested structural, descriptive, and data-quality checks."""
    if frame.empty:
        raise ValueError("cannot explore an empty DataFrame")
    if TARGET_COLUMN not in frame.columns:
        raise ValueError("target column {!r} is missing".format(TARGET_COLUMN))

    lines = [
        "Dataset: UCI Wine Quality (same CSV as Lab 9)",
        "Prediction target: {}".format(TARGET_COLUMN),
        "Shape (rows, columns): {}".format(frame.shape),
        "Columns: {}".format(list(frame.columns)),
        "Feature columns: {}".format(
            [column for column in frame.columns if column != TARGET_COLUMN]
        ),
        "",
        "DataFrame info:",
    ]
    info = io.StringIO()
    frame.info(buf=info)
    lines.append(info.getvalue().rstrip())
    lines.extend(["", "Descriptive statistics (describe(include='all')):"])
    lines.append(frame.describe(include="all").to_string())
    lines.extend(
        [
            "",
            "Missing values by column:",
            frame.isna().sum().to_string(),
            "Total missing values: {}".format(int(frame.isna().sum().sum())),
            "Exact duplicate rows: {}".format(int(frame.duplicated().sum())),
            "",
            "Categorical value counts:",
        ]
    )
    categorical_columns = frame.select_dtypes(
        include=["object", "string", "category"]
    ).columns
    if len(categorical_columns):
        for column in categorical_columns:
            lines.append("{}:".format(column))
            lines.append(frame[column].value_counts(dropna=False).to_string())
    else:
        lines.append("No categorical columns detected.")
    lines.extend(
        [
            "",
            "Target value counts:",
            frame[TARGET_COLUMN].value_counts(dropna=False).sort_index().to_string(),
        ]
    )
    return "\n".join(
        line.rstrip() for line in "\n".join(lines).splitlines()
    ) + "\n"


def preprocess_dataset(
    frame: pd.DataFrame, target: str = TARGET_COLUMN
) -> tuple[pd.DataFrame, list[str]]:
    """Remove exact duplicates, handle missing values, and encode categories."""
    if frame.empty:
        raise ValueError("cannot preprocess an empty DataFrame")
    if target not in frame.columns:
        raise ValueError("target column {!r} is missing".format(target))

    cleaned = frame.copy()
    original_rows = len(cleaned)
    duplicate_count = int(cleaned.duplicated().sum())
    cleaned = cleaned.drop_duplicates().copy()
    decisions = [
        "Removed {} exact duplicate rows ({} -> {} rows); identical full records "
        "do not add distinct observations.".format(
            duplicate_count, original_rows, len(cleaned)
        )
    ]

    missing_target_count = int(cleaned[target].isna().sum())
    if missing_target_count:
        cleaned = cleaned.dropna(subset=[target]).copy()
        decisions.append(
            "Removed {} rows with a missing target {!r}; a prediction label "
            "cannot be imputed from the features.".format(missing_target_count, target)
        )

    numeric_target = pd.to_numeric(cleaned[target], errors="raise")
    if not numeric_target.dropna().map(
        lambda value: float(value).is_integer()
    ).all():
        raise ValueError("target column {!r} must contain integer values".format(target))
    cleaned[target] = numeric_target.astype("int64")
    decisions.append(
        "Converted target {!r} to int64 after verifying its non-missing values "
        "are whole numbers.".format(target)
    )

    feature_columns = [column for column in cleaned.columns if column != target]
    numeric_columns = cleaned[feature_columns].select_dtypes(
        include=["number"]
    ).columns
    categorical_columns = cleaned[feature_columns].select_dtypes(
        include=["object", "string", "category", "bool"]
    ).columns

    for column in numeric_columns:
        missing_count = int(cleaned[column].isna().sum())
        if missing_count:
            median = cleaned[column].median()
            if pd.isna(median):
                raise ValueError(
                    "numeric feature {!r} has no non-missing values to calculate "
                    "a median".format(column)
                )
            cleaned[column] = cleaned[column].fillna(median)
            decisions.append(
                "Filled {} missing values in numeric feature {!r} with its "
                "median ({}).".format(missing_count, column, median)
            )

    for column in categorical_columns:
        missing_count = int(cleaned[column].isna().sum())
        if missing_count:
            modes = cleaned[column].mode(dropna=True)
            if modes.empty:
                raise ValueError(
                    "categorical feature {!r} has no non-missing value to use "
                    "as its mode".format(column)
                )
            mode = modes.iloc[0]
            cleaned[column] = cleaned[column].fillna(mode)
            decisions.append(
                "Filled {} missing values in categorical feature {!r} with its "
                "mode ({!r}).".format(missing_count, column, mode)
            )

    if len(categorical_columns):
        cleaned = pd.get_dummies(
            cleaned, columns=list(categorical_columns), dtype="int64"
        )
        decisions.append(
            "One-hot encoded categorical feature(s) {} as integer indicator "
            "columns; the original categorical columns were replaced.".format(
                list(categorical_columns)
            )
        )
    else:
        decisions.append("No categorical features needed encoding.")

    remaining_missing = int(cleaned.isna().sum().sum())
    if remaining_missing:
        raise ValueError(
            "preprocessing left {} missing values".format(remaining_missing)
        )

    decisions.extend(
        [
            "Retained target column {!r}; no prediction model was trained.".format(
                target
            ),
            "Final rows: {}; final columns: {}.".format(len(cleaned), len(cleaned.columns)),
        ]
    )
    return cleaned, decisions


def save_quality_plot(frame: pd.DataFrame, destination: Path = QUALITY_PLOT) -> None:
    """Save a histogram of the numeric prediction target."""
    if TARGET_COLUMN not in frame.columns:
        raise ValueError("target column {!r} is missing".format(TARGET_COLUMN))
    destination.parent.mkdir(parents=True, exist_ok=True)
    quality = pd.to_numeric(frame[TARGET_COLUMN], errors="raise")
    bins = range(int(quality.min()), int(quality.max()) + 2)
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.hist(quality, bins=bins, color="#803072", edgecolor="white", align="left")
    axis.set(
        title="Wine Quality Score Distribution (Lab 9 Dataset)",
        xlabel="Quality score",
        ylabel="Number of records",
        xticks=list(range(int(quality.min()), int(quality.max()) + 1)),
    )
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()
    figure.savefig(destination, dpi=150)
    plt.close(figure)


def run(output_dir: Path = ROOT) -> tuple[str, list[str]]:
    """Generate the EDA, plot, processed CSV, and decision log."""
    output_dir.mkdir(parents=True, exist_ok=True)
    raw = load_dataset()
    summary = build_eda_summary(raw)
    cleaned, decisions = preprocess_dataset(raw)
    save_quality_plot(raw, output_dir / QUALITY_PLOT.name)
    cleaned.to_csv(output_dir / PROCESSED_CSV.name, index=False)
    (output_dir / EDA_SUMMARY.name).write_text(summary, encoding="utf-8")
    log = "\n".join(
        [
            "Dataset source: Lab-9/wine_quality.csv (UCI Wine Quality)",
            "Target: {}".format(TARGET_COLUMN),
            "Rows before: {}".format(len(raw)),
            "Rows after: {}".format(len(cleaned)),
            "Decisions:",
        ]
        + ["- " + decision for decision in decisions]
    )
    (output_dir / PREPROCESSING_LOG.name).write_text(log + "\n", encoding="utf-8")
    return summary, decisions


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT,
        help="directory for the report, plot, processed CSV, and log",
    )
    args = parser.parse_args(argv)
    summary, decisions = run(args.output_dir)
    print(summary, end="")
    print("\nPreprocessing decisions:")
    for decision in decisions:
        print("- " + decision)
    print("Saved processed CSV:", args.output_dir / PROCESSED_CSV.name)
    print("Saved plot:", args.output_dir / QUALITY_PLOT.name)
    print("Saved preprocessing log:", args.output_dir / PREPROCESSING_LOG.name)


if __name__ == "__main__":
    main()
