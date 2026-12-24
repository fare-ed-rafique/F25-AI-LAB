"""Download and inspect the UCI Wine Quality CSV; no model is trained."""

import argparse
import csv
from pathlib import Path
from urllib.request import urlopen

import pandas as pd


DATASET_URL = "https://archive.ics.uci.edu/static/public/186/data.csv"
DATASET_PAGE = "https://archive.ics.uci.edu/dataset/186/wine+quality"
DATASET_LICENSE = "Creative Commons Attribution 4.0 International (CC BY 4.0)"
DATASET_PATH = Path(__file__).parent / "wine_quality.csv"
TARGET_COLUMN = "quality"


def download_dataset(destination: Path = DATASET_PATH) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(DATASET_URL, timeout=60) as response:
        content = response.read()
    if not content:
        raise ValueError("the dataset download returned an empty file")
    destination.write_bytes(content)


def load_dataset(csv_path: Path = DATASET_PATH) -> pd.DataFrame:
    if not csv_path.is_file():
        raise FileNotFoundError(
            "CSV not found at {}. Run without --csv to download the dataset.".format(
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
    return frame


def describe_prediction_task(
    frame: pd.DataFrame, target: str = TARGET_COLUMN
) -> dict:
    if frame.empty:
        raise ValueError("cannot describe an empty DataFrame")
    if target not in frame.columns:
        raise ValueError("target column {!r} is missing".format(target))
    return {
        "shape": frame.shape,
        "columns": tuple(str(column) for column in frame.columns),
        "target": target,
        "features": tuple(str(column) for column in frame.columns if column != target),
    }


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--csv",
        type=Path,
        help="inspect a different local CSV instead of the bundled dataset",
    )
    parser.add_argument(
        "--download",
        action="store_true",
        help="download/replace the bundled CSV from the UCI source",
    )
    args = parser.parse_args(argv)

    csv_path = args.csv or DATASET_PATH
    if args.download or (args.csv is None and not csv_path.exists()):
        download_dataset(csv_path)

    frame = load_dataset(csv_path)
    summary = describe_prediction_task(frame)

    print("Source:", DATASET_PAGE)
    print("CSV:", csv_path.name if args.csv is None else csv_path)
    print("License:", DATASET_LICENSE)
    print("First five rows (df.head()):")
    with pd.option_context("display.max_columns", None, "display.width", 180):
        print(frame.head())
        print()
        print("Last five rows (df.tail()):")
        print(frame.tail())
    print()
    print("Shape (rows, columns):", summary["shape"])
    print("Columns:", list(summary["columns"]))
    print("Suggested regression target:", summary["target"])
    print("Candidate input features:", list(summary["features"]))
    print("No model was trained; this lab only gathers and inspects data.")


if __name__ == "__main__":
    main()
