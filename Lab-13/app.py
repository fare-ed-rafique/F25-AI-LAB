"""Flask app for the Lab 13 Titanic survival pipeline."""

import math
import os
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, render_template, request


ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "titanic_best_pipeline.joblib"
DATASET_PATH = ROOT / "train.csv"

FEATURE_COLUMNS = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked"]
NUMERIC_FEATURES = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
CATEGORICAL_FEATURES = ["Sex", "Embarked"]
FEATURE_LABELS = {
    "Pclass": "Passenger class",
    "Sex": "Sex",
    "Age": "Age",
    "SibSp": "Siblings/spouses aboard",
    "Parch": "Parents/children aboard",
    "Fare": "Fare",
    "Embarked": "Port of embarkation",
}


def load_pipeline():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            "titanic_best_pipeline.joblib not found. Run lab13_titanic_ml.py first."
        )
    return joblib.load(MODEL_PATH)


PIPELINE = load_pipeline()
dataset = pd.read_csv(DATASET_PATH)
FEATURE_STATS = {
    column: {
        "min": float(dataset[column].min()),
        "max": float(dataset[column].max()),
        "default": float(dataset[column].median()),
    }
    for column in NUMERIC_FEATURES
}

app = Flask(__name__)


def parse_form(form):
    values = {}
    errors = {}

    for column in NUMERIC_FEATURES:
        raw_value = str(form.get(column, "")).strip()
        if not raw_value:
            errors[column] = "{} is required.".format(FEATURE_LABELS[column])
            continue
        try:
            value = float(raw_value)
        except (TypeError, ValueError):
            errors[column] = "{} must be a valid number.".format(FEATURE_LABELS[column])
            continue
        if not math.isfinite(value):
            errors[column] = "{} must be a finite number.".format(FEATURE_LABELS[column])
            continue

        if column == "Pclass" and value not in {1.0, 2.0, 3.0}:
            errors[column] = "Passenger class must be 1, 2, or 3."
            continue
        if column == "Age" and value < 0:
            errors[column] = "Age cannot be negative."
            continue
        if column in {"SibSp", "Parch"} and (value < 0 or not value.is_integer()):
            errors[column] = "{} must be a non-negative whole number.".format(
                FEATURE_LABELS[column]
            )
            continue
        if column == "Fare" and value < 0:
            errors[column] = "Fare cannot be negative."
            continue

        limits = FEATURE_STATS[column]
        if value < limits["min"] or value > limits["max"]:
            errors[column] = "{} must be from {:.6g} to {:.6g}.".format(
                FEATURE_LABELS[column], limits["min"], limits["max"]
            )
            continue
        values[column] = value

    sex = str(form.get("Sex", "")).strip().lower()
    if sex not in {"male", "female"}:
        errors["Sex"] = "Choose male or female."
    else:
        values["Sex"] = sex

    embarked = str(form.get("Embarked", "")).strip().upper()
    if embarked not in {"C", "Q", "S"}:
        errors["Embarked"] = "Choose C, Q, or S."
    else:
        values["Embarked"] = embarked

    if errors:
        return None, errors
    return pd.DataFrame([values], columns=FEATURE_COLUMNS), errors


@app.route("/", methods=["GET", "POST"])
def index():
    form_values = {
        column: str(round(stats["default"], 6))
        for column, stats in FEATURE_STATS.items()
    }
    form_values["Pclass"] = "3"
    form_values["Sex"] = "male"
    form_values["Embarked"] = "S"
    prediction = None
    probability = None
    errors = {}

    if request.method == "POST":
        form_values = {
            column: request.form.get(column, "")
            for column in FEATURE_COLUMNS
        }
        features, errors = parse_form(request.form)
        if features is not None:
            prediction = int(PIPELINE.predict(features)[0])
            classifier = PIPELINE.named_steps["classifier"]
            if hasattr(classifier, "predict_proba"):
                probability = float(PIPELINE.predict_proba(features)[0][prediction])

    return render_template(
        "index.html",
        numeric_features=NUMERIC_FEATURES,
        feature_labels=FEATURE_LABELS,
        feature_stats=FEATURE_STATS,
        form_values=form_values,
        prediction=prediction,
        probability=probability,
        errors=errors,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=True)
