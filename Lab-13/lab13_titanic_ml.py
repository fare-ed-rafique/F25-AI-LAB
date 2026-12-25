"""Titanic revision: EDA, preprocessing, compare four classifiers, and save winner."""

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC


ROOT = Path(__file__).resolve().parent
DATASET_PATH = ROOT / "train.csv"
TARGET_COLUMN = "Survived"
NUMERIC_FEATURES = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
CATEGORICAL_FEATURES = ["Sex", "Embarked"]
FEATURE_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TEST_SIZE = 0.2
RANDOM_STATE = 42


def load_titanic(path: Path = DATASET_PATH) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(
            "train.csv not found at {}. Download it using DATA_SOURCE_URL in README.md.".format(path)
        )
    frame = pd.read_csv(path)
    if frame.empty:
        raise ValueError("Titanic dataset contains no rows")
    if TARGET_COLUMN not in frame.columns:
        raise ValueError("Target column 'Survived' is missing")
    missing_features = [column for column in FEATURE_COLUMNS if column not in frame.columns]
    if missing_features:
        raise ValueError("Missing required features: {}".format(missing_features))
    if frame[TARGET_COLUMN].isna().any():
        raise ValueError("Target column contains missing values")
    if frame.duplicated().any():
        frame = frame.drop_duplicates().copy()
    return frame


def build_preprocessor() -> ColumnTransformer:
    numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("numeric", numeric, NUMERIC_FEATURES),
            ("categorical", categorical, CATEGORICAL_FEATURES),
        ]
    )


def model_definitions() -> dict:
    preprocessor = build_preprocessor()
    return {
        "Logistic Regression": Pipeline(
            [
                ("preprocessor", preprocessor),
                (
                    "classifier",
                    LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
                ),
            ]
        ),
        "Decision Tree": Pipeline(
            [
                ("preprocessor", build_preprocessor()),
                (
                    "classifier",
                    DecisionTreeClassifier(random_state=RANDOM_STATE),
                ),
            ]
        ),
        "Random Forest": Pipeline(
            [
                ("preprocessor", build_preprocessor()),
                (
                    "classifier",
                    RandomForestClassifier(
                        n_estimators=200, random_state=RANDOM_STATE, n_jobs=-1
                    ),
                ),
            ]
        ),
        "SVM": Pipeline(
            [
                ("preprocessor", build_preprocessor()),
                (
                    "classifier",
                    SVC(kernel="rbf", C=1.0, gamma="scale", random_state=RANDOM_STATE),
                ),
            ]
        ),
    }


def train_compare_save(frame: pd.DataFrame, output_dir: Path = ROOT):
    features = frame[FEATURE_COLUMNS].copy()
    target = frame[TARGET_COLUMN].astype("int64")

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=target,
    )

    results = []
    fitted_models = {}
    error_details = {}
    for name, pipeline in model_definitions().items():
        pipeline.fit(x_train, y_train)
        predictions = pipeline.predict(x_test)
        accuracy = float(accuracy_score(y_test, predictions))
        fitted_models[name] = pipeline
        results.append({"model": name, "test_accuracy": accuracy})
        error_details[name] = confusion_matrix(
            y_test, predictions, labels=[0, 1]
        ).tolist()

    results.sort(key=lambda row: (-row["test_accuracy"], row["model"]))
    best_name = results[0]["model"]
    best_pipeline = fitted_models[best_name]
    model_path = output_dir / "titanic_best_pipeline.joblib"
    joblib.dump(best_pipeline, model_path)

    reload_predictions = joblib.load(model_path).predict(x_test)
    reload_agrees = bool(
        (reload_predictions == best_pipeline.predict(x_test)).all()
    )

    comparison = {
        "dataset": "Lab-13/train.csv",
        "dataset_source_url": "https://www.kaggle.com/c/titanic/data",
        "download_mirror": "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv",
        "target": TARGET_COLUMN,
        "features": FEATURE_COLUMNS,
        "excluded": ["PassengerId", "Name", "Ticket", "Cabin", "Survived"],
        "split": {
            "test_size": TEST_SIZE,
            "random_state": RANDOM_STATE,
            "stratify": "Survived",
            "training_rows": len(x_train),
            "test_rows": len(x_test),
        },
        "preprocessing": {
            "numeric": NUMERIC_FEATURES,
            "numeric_steps": ["median imputation", "standard scaling"],
            "categorical": CATEGORICAL_FEATURES,
            "categorical_steps": ["most-frequent imputation", "one-hot encoding"],
            "fitted": "inside pipelines using training folds only",
        },
        "model_settings": {
            "Logistic Regression": {"max_iter": 1000, "random_state": 42},
            "Decision Tree": {"random_state": 42},
            "Random Forest": {"n_estimators": 200, "random_state": 42, "n_jobs": -1},
            "SVM": {"kernel": "rbf", "C": 1.0, "gamma": "scale", "random_state": 42},
        },
        "results": results,
        "confusion_matrices_labels_0_1": error_details,
        "best_model": best_name,
        "models_tied_at_best_accuracy": [
            row["model"]
            for row in results
            if row["test_accuracy"] == results[0]["test_accuracy"]
        ],
        "saved_pipeline": model_path.name,
        "reload_predictions_agree": reload_agrees,
    }
    (output_dir / "model_comparison.json").write_text(
        json.dumps(comparison, indent=2) + "\n", encoding="utf-8"
    )

    report = [
        "Titanic Machine Learning Revision",
        "Dataset: Titanic train.csv (891 rows)",
        "Source: https://www.kaggle.com/c/titanic/data",
        "Target: Survived (0 = did not survive, 1 = survived)",
        "Selected features: {}".format(", ".join(FEATURE_COLUMNS)),
        "Excluded: PassengerId, Name, Ticket, Cabin, Survived",
        "",
        "Head:",
        frame.head().to_string(),
        "",
        "Tail:",
        frame.tail().to_string(),
        "",
        "Shape: {}".format(frame.shape),
        "Columns: {}".format(list(frame.columns)),
        "Data types:",
        frame.dtypes.to_string(),
        "",
        "Missing-value counts:",
        frame.isna().sum().to_string(),
        "Exact duplicate row count: {}".format(int(frame.duplicated().sum())),
        "Target distribution:",
        frame[TARGET_COLUMN].value_counts().sort_index().to_string(),
        "",
        "Relationship: sex vs survival:",
        pd.crosstab(frame["Sex"], frame[TARGET_COLUMN], normalize="index").to_string(),
        "",
        "Relationship: passenger class vs survival:",
        pd.crosstab(frame["Pclass"], frame[TARGET_COLUMN], normalize="index").to_string(),
        "",
        "Missing values: Age=177, Embarked=2, Cabin=687",
        "Numeric preprocessing: median imputation, standard scaling",
        "Categorical preprocessing: most-frequent imputation, one-hot encoding",
        "The preprocessing is inside each pipeline and is fitted on training rows only.",
        "",
        "Split: test_size=0.2, random_state=42, stratify=Survived",
        "Training rows: {}; test rows: {}".format(len(x_train), len(x_test)),
        "",
        "Test accuracy comparison:",
    ]
    for row in results:
        report.append(
            "{}: {:.4f}".format(row["model"], row["test_accuracy"])
        )
    report.extend(
        [
            "",
            "Best model: {}".format(best_name),
            "Limitation: one held-out split is sensitive to dataset version and",
            "sampling. Accuracy also does not show every harmful error pattern;",
            "the confusion matrices are included in model_comparison.json.",
            "Reload verification: {}".format(
                "passed" if reload_agrees else "failed"
            ),
            "Saved pipeline: {}".format(model_path.name),
        ]
    )
    (output_dir / "eda_preprocessing_report.txt").write_text(
        "\n".join(
            line.rstrip()
            for line in "\n".join(report).splitlines()
        ) + "\n",
        encoding="utf-8",
    )

    predictions = pd.DataFrame(
        {
            "source_row_index": x_test.index,
            "actual_survived": y_test,
            "predicted_survived": best_pipeline.predict(x_test),
        }
    )
    predictions["correct"] = (
        predictions["actual_survived"] == predictions["predicted_survived"]
    )
    predictions.to_csv(output_dir / "test_predictions.csv", index=False)
    return comparison, predictions, model_path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DATASET_PATH)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    frame = load_titanic(args.csv)
    comparison, predictions, model_path = train_compare_save(
        frame, args.output_dir
    )
    print("Dataset shape:", frame.shape)
    print("Target distribution:")
    print(frame[TARGET_COLUMN].value_counts().sort_index().to_string())
    for row in comparison["results"]:
        print("{}: {:.4f}".format(row["model"], row["test_accuracy"]))
    print("Best model:", comparison["best_model"])
    print("Saved pipeline:", model_path)
    print("Test predictions:", len(predictions))


if __name__ == "__main__":
    main()
