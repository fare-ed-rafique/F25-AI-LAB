"""Train, evaluate, and save a regression model using the Lab 10 dataset."""

import argparse
import json
import math
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


ROOT = Path(__file__).parent
DATASET_PATH = ROOT.parent / "Lab-10" / "wine_quality_processed.csv"
TARGET_COLUMN = "quality"
TEST_SIZE = 0.2
RANDOM_STATE = 42
MODEL_NAME = "RandomForestRegressor"


def load_processed_dataset(csv_path: Path = DATASET_PATH) -> pd.DataFrame:
    """Load Lab 10's processed CSV and validate its model-ready columns."""
    if not csv_path.is_file():
        raise FileNotFoundError(
            "Lab 10 processed CSV not found at {}. Run Lab-10/lab10_eda_preprocessing.py first.".format(
                csv_path
            )
        )
    frame = pd.read_csv(csv_path)
    if frame.empty:
        raise ValueError("the processed CSV contains no data rows")
    if TARGET_COLUMN not in frame.columns:
        raise ValueError("target column {!r} is missing".format(TARGET_COLUMN))
    if frame.columns.duplicated().any():
        raise ValueError("the processed CSV contains duplicate column names")
    if frame.isna().any().any():
        raise ValueError("the processed CSV contains missing values")
    if not pd.api.types.is_numeric_dtype(frame[TARGET_COLUMN]):
        raise ValueError("target column {!r} must be numeric for regression".format(TARGET_COLUMN))

    feature_columns = [column for column in frame.columns if column != TARGET_COLUMN]
    if not feature_columns:
        raise ValueError("the processed CSV has no feature columns")
    non_numeric = [
        column
        for column in feature_columns
        if not pd.api.types.is_numeric_dtype(frame[column])
    ]
    if non_numeric:
        raise ValueError(
            "all processed features must be numeric; found {}".format(non_numeric)
        )
    return frame


def evaluate_regression(actual: pd.Series, predicted) -> dict[str, float]:
    """Calculate regression-only metrics in the target's original units."""
    if len(actual) == 0:
        raise ValueError("cannot evaluate predictions for an empty test set")
    if len(actual) != len(predicted):
        raise ValueError("actual and predicted values must have equal lengths")
    mse = float(mean_squared_error(actual, predicted))
    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "mse": mse,
        "rmse": math.sqrt(mse),
        "r_squared": float(r2_score(actual, predicted)),
    }


def train_evaluate_save(
    frame: pd.DataFrame, output_dir: Path = ROOT
) -> tuple[dict[str, float], pd.DataFrame, Path]:
    """Split once, fit on training rows, evaluate the holdout, and save artifacts."""
    if frame.empty:
        raise ValueError("cannot train on an empty DataFrame")
    if TARGET_COLUMN not in frame.columns:
        raise ValueError("target column {!r} is missing".format(TARGET_COLUMN))

    features = frame.drop(columns=[TARGET_COLUMN])
    target = frame[TARGET_COLUMN]
    if len(features) < 5:
        raise ValueError("at least five rows are required for an 80/20 split")

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
    )
    model = RandomForestRegressor(
        n_estimators=200,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    model.fit(x_train, y_train)
    test_predictions = model.predict(x_test)
    metrics = evaluate_regression(y_test, test_predictions)

    output_dir.mkdir(parents=True, exist_ok=True)
    model_path = output_dir / "wine_quality_random_forest.joblib"
    model_bundle = {
        "model": model,
        "target": TARGET_COLUMN,
        "feature_columns": list(features.columns),
        "test_size": TEST_SIZE,
        "random_state": RANDOM_STATE,
    }
    joblib.dump(model_bundle, model_path)

    reloaded_bundle = joblib.load(model_path)
    if reloaded_bundle["feature_columns"] != list(x_test.columns):
        raise ValueError("reloaded model feature columns do not match test data")
    reloaded_predictions = reloaded_bundle["model"].predict(x_test)
    max_prediction_difference = max(
        abs(float(saved) - float(original))
        for saved, original in zip(reloaded_predictions, test_predictions)
    )
    if max_prediction_difference > 1e-12:
        raise ValueError(
            "reloaded model predictions differ from the original predictions"
        )

    predictions = pd.DataFrame(
        {
            "source_row_index": x_test.index,
            "actual_quality": y_test,
            "predicted_quality": reloaded_predictions,
        }
    )
    predictions["absolute_error"] = (
        predictions["actual_quality"] - predictions["predicted_quality"]
    ).abs()
    predictions.index.name = "test_position"
    predictions_path = output_dir / "test_predictions.csv"
    predictions.to_csv(predictions_path, index=True)

    metrics_data = {
        "dataset": "Lab-10/wine_quality_processed.csv",
        "target": TARGET_COLUMN,
        "task": "regression",
        "model": MODEL_NAME,
        "model_parameters": {
            "n_estimators": 200,
            "random_state": RANDOM_STATE,
            "n_jobs": -1,
        },
        "split": {
            "test_size": TEST_SIZE,
            "random_state": RANDOM_STATE,
            "training_rows": len(x_train),
            "test_rows": len(x_test),
            "feature_columns": list(features.columns),
        },
        "test_metrics": metrics,
        "saved_model_reload_verified": True,
        "max_prediction_difference_after_reload": max_prediction_difference,
    }
    (output_dir / "evaluation_metrics.json").write_text(
        json.dumps(metrics_data, indent=2) + "\n", encoding="utf-8"
    )

    report_lines = [
        "Dataset: Lab-10/wine_quality_processed.csv",
        "Task: regression (numeric target)",
        "Target: {}".format(TARGET_COLUMN),
        "Features: {}".format(", ".join(features.columns)),
        "Model: {} (200 trees)".format(MODEL_NAME),
        "Split: 80% train / 20% test; random_state={}".format(RANDOM_STATE),
        "Training rows: {}".format(len(x_train)),
        "Held-out test rows: {}".format(len(x_test)),
        "",
        "Held-out test metrics (not training accuracy):",
        "MAE: {:.4f} quality points".format(metrics["mae"]),
        "MSE: {:.4f} squared quality points".format(metrics["mse"]),
        "RMSE: {:.4f} quality points".format(metrics["rmse"]),
        "R-squared: {:.4f}".format(metrics["r_squared"]),
        "",
        "Interpretation:",
        "MAE is the average absolute prediction error in quality-score points.",
        "RMSE is in quality-score points and gives larger errors more influence.",
        "R-squared compares model predictions with predicting the test-set mean; "
        "it can be negative when predictions are worse than that baseline.",
        "This is one reproducible holdout result, not a guarantee of performance "
        "on future samples. Wine quality scores are concentrated around 5 and 6, "
        "so rare scores and a single random split limit how broadly these metrics "
        "generalize. Cross-validation and additional suitable data could improve "
        "the reliability assessment.",
        "",
        "Model saved: {}".format(model_path.name),
        "Reload check: passed; maximum prediction difference {:.12g}".format(
            max_prediction_difference
        ),
        "Test predictions saved: {}".format(predictions_path.name),
        "The test set was not used for fitting or parameter tuning.",
    ]
    (output_dir / "training_output.txt").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )
    return metrics, predictions, model_path


def run(
    dataset_path: Path = DATASET_PATH, output_dir: Path = ROOT
) -> tuple[dict[str, float], pd.DataFrame, Path]:
    """Load the Lab 10 CSV and run the fixed train/test workflow."""
    frame = load_processed_dataset(dataset_path)
    return train_evaluate_save(frame, output_dir)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--csv",
        type=Path,
        default=DATASET_PATH,
        help="processed Lab 10 CSV; defaults to the bundled Lab-10 output",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT,
        help="directory for model, metrics, predictions, and text report",
    )
    args = parser.parse_args(argv)
    metrics, predictions, model_path = run(args.csv, args.output_dir)
    print("Task: regression; target:", TARGET_COLUMN)
    print("Model:", MODEL_NAME)
    print("Split: test_size={}, random_state={}".format(TEST_SIZE, RANDOM_STATE))
    print("Held-out test rows:", len(predictions))
    print("Held-out test metrics:")
    for metric, value in metrics.items():
        print("{}: {:.4f}".format(metric.upper(), value))
    print("Saved and reloaded model:", model_path)
    print("Saved predictions:", args.output_dir / "test_predictions.csv")
    print("Saved report:", args.output_dir / "training_output.txt")


if __name__ == "__main__":
    main()
