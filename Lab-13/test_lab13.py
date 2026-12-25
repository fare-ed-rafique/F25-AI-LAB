"""Tests for the Lab 13 Titanic model workflow and Flask application."""

import json
import tempfile
import unittest
from pathlib import Path

import joblib
import pandas as pd

from app import app, parse_form
from lab13_titanic_ml import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    load_titanic,
    train_compare_save,
)


VALID_ONE = {
    "Pclass": "1",
    "Sex": "female",
    "Age": "29",
    "SibSp": "0",
    "Parch": "0",
    "Fare": "100",
    "Embarked": "C",
}

VALID_TWO = {
    "Pclass": "3",
    "Sex": "male",
    "Age": "22",
    "SibSp": "1",
    "Parch": "0",
    "Fare": "7.25",
    "Embarked": "S",
}


class Lab13Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        app.config.update(TESTING=True)

    def test_dataset_target_and_selected_features(self):
        frame = load_titanic()
        self.assertEqual(frame.shape, (891, 12))
        self.assertIn(TARGET_COLUMN, frame.columns)
        self.assertEqual(len(FEATURE_COLUMNS), 7)
        self.assertNotIn(TARGET_COLUMN, FEATURE_COLUMNS)

    def test_four_model_comparison_and_saved_pipeline(self):
        frame = load_titanic()
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            comparison, predictions, model_path = train_compare_save(frame, output)
            self.assertEqual(len(comparison["results"]), 4)
            self.assertEqual(len(predictions), 179)
            self.assertTrue((output / "model_comparison.json").is_file())
            self.assertTrue((output / "eda_preprocessing_report.txt").is_file())
            pipeline = joblib.load(model_path)
            prediction = pipeline.predict(frame.loc[[0], FEATURE_COLUMNS])[0]
            self.assertIn(int(prediction), {0, 1})

    def test_page_contains_all_fields_and_predict_button(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        for column in FEATURE_COLUMNS:
            self.assertIn('name="' + column + '"', html)
        self.assertIn(">Predict<", html)

    def test_two_valid_inputs_return_predictions(self):
        for form in (VALID_ONE, VALID_TWO):
            with self.subTest(form=form):
                response = self.client.post("/", data=form)
                html = response.get_data(as_text=True)
                self.assertIn("Predicted result", html)
                self.assertNotIn("Please correct the following", html)

    def test_invalid_missing_and_non_numeric_inputs_are_rejected(self):
        features, errors = parse_form({})
        self.assertIsNone(features)
        self.assertTrue(errors)

        invalid = dict(VALID_ONE)
        invalid["Age"] = "not-a-number"
        response = self.client.post("/", data=invalid)
        html = response.get_data(as_text=True)
        self.assertIn("Age must be a valid number", html)


if __name__ == "__main__":
    unittest.main()
