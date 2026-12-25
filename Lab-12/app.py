"""Flask web app for predicting wine quality with the Lab 11 model."""

import math
import os
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, render_template, request


ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "model.pkl"
DATASET_PATH = ROOT.parent / "Lab-10" / "wine_quality_processed.csv"

FEATURE_LABELS = {
    "fixed_acidity": "Fixed acidity",
    "volatile_acidity": "Volatile acidity",
    "citric_acid": "Citric acid",
    "residual_sugar": "Residual sugar",
    "chlorides": "Chlorides",
    "free_sulfur_dioxide": "Free sulfur dioxide",
    "total_sulfur_dioxide": "Total sulfur dioxide",
    "density": "Density",
    "pH": "pH",
    "sulphates": "Sulphates",
    "alcohol": "Alcohol",
    "color_red": "Red wine",
    "color_white": "White wine",
}


def load_model():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            "Lab 12 model.pkl not found. Copy the Lab 11 saved model to Lab-12/model.pkl."
        )
    return joblib.load(MODEL_PATH)


MODEL_BUNDLE = load_model()
MODEL = MODEL_BUNDLE["model"]
FEATURE_COLUMNS = MODEL_BUNDLE["feature_columns"]

dataset = pd.read_csv(DATASET_PATH)
numeric_features = [
    column for column in FEATURE_COLUMNS if column not in {"color_red", "color_white"}
]
FEATURE_STATS = {
    column: {
        "min": float(dataset[column].min()),
        "max": float(dataset[column].max()),
        "default": float(dataset[column].mean()),
    }
    for column in numeric_features
}

app = Flask(__name__)


def parse_form(form):
    values = {}
    errors = {}

    for column in numeric_features:
        raw_value = form.get(column, "").strip()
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
        limits = FEATURE_STATS[column]
        if value < limits["min"] or value > limits["max"]:
            errors[column] = "{} must be from {:.6g} to {:.6g}.".format(
                FEATURE_LABELS[column], limits["min"], limits["max"]
            )
            continue
        values[column] = value

    wine_color = form.get("wine_color", "")
    if wine_color not in {"red", "white"}:
        errors["wine_color"] = "Choose exactly one wine color: red or white."
    else:
        values["color_red"] = 1.0 if wine_color == "red" else 0.0
        values["color_white"] = 1.0 if wine_color == "white" else 0.0

    if len(errors):
        return None, errors

    ordered_values = {column: values[column] for column in FEATURE_COLUMNS}
    return pd.DataFrame([ordered_values], columns=FEATURE_COLUMNS), errors


@app.route("/", methods=["GET", "POST"])
def index():
    prediction = None
    errors = {}
    form_values = {
        column: str(round(stats["default"], 6))
        for column, stats in FEATURE_STATS.items()
    }
    form_values["wine_color"] = "red"

    if request.method == "POST":
        form_values = {
            column: request.form.get(column, "")
            for column in numeric_features
        }
        form_values["wine_color"] = request.form.get("wine_color", "")
        features, errors = parse_form(request.form)
        if features is not None:
            prediction = float(MODEL.predict(features)[0])

    return render_template(
        "index.html",
        feature_columns=numeric_features,
        feature_labels=FEATURE_LABELS,
        feature_stats=FEATURE_STATS,
        form_values=form_values,
        prediction=prediction,
        errors=errors,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=True)
