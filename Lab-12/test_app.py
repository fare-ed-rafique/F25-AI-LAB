"""Tests for the Lab 12 Flask wine-quality app."""

import unittest

import pandas as pd

from app import FEATURE_COLUMNS, MODEL, DATASET_PATH, parse_form


VALID_ROW_ONE = {
    "fixed_acidity": "7.4",
    "volatile_acidity": "0.70",
    "citric_acid": "0.0",
    "residual_sugar": "1.9",
    "chlorides": "0.076",
    "free_sulfur_dioxide": "11",
    "total_sulfur_dioxide": "34",
    "density": "0.9978",
    "pH": "3.51",
    "sulphates": "0.56",
    "alcohol": "9.4",
    "wine_color": "red",
}

VALID_ROW_TWO = {
    "fixed_acidity": "6.9",
    "volatile_acidity": "0.28",
    "citric_acid": "0.34",
    "residual_sugar": "1.8",
    "chlorides": "0.044",
    "free_sulfur_dioxide": "26",
    "total_sulfur_dioxide": "130",
    "density": "0.9937",
    "pH": "3.21",
    "sulphates": "0.48",
    "alcohol": "11.0",
    "wine_color": "white",
}


class Lab12AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = __import__("app").app
        cls.app.config.update(TESTING=True)
        cls.client = cls.app.test_client()

    def test_page_has_all_features_predict_button_and_color_choice(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        for column in FEATURE_COLUMNS:
            if column not in {"color_red", "color_white"}:
                self.assertIn('name="' + column + '"', html)
        self.assertIn('name="wine_color"', html)
        self.assertIn(">Predict<", html)

    def test_two_valid_examples_return_predictions(self):
        for form in (VALID_ROW_ONE, VALID_ROW_TWO):
            with self.subTest(form=form):
                response = self.client.post("/", data=form)
                html = response.get_data(as_text=True)
                self.assertIn("Estimated wine quality", html)
                self.assertNotIn("Please correct the following", html)

    def test_invalid_number_returns_helpful_error(self):
        invalid = dict(VALID_ROW_ONE)
        invalid["fixed_acidity"] = "not-a-number"
        response = self.client.post("/", data=invalid)
        html = response.get_data(as_text=True)
        self.assertIn("Fixed acidity must be a valid number", html)

    def test_missing_and_out_of_range_values_are_rejected(self):
        features, errors = parse_form({})
        self.assertIsNone(features)
        self.assertTrue(errors)

        out_of_range = dict(VALID_ROW_ONE)
        out_of_range["density"] = "9"
        features, errors = parse_form(out_of_range)
        self.assertIsNone(features)
        self.assertIn("density", errors)

    def test_model_uses_expected_feature_order(self):
        frame = pd.read_csv(DATASET_PATH)
        features = frame.loc[[0], FEATURE_COLUMNS]
        prediction = float(MODEL.predict(features)[0])
        self.assertTrue(prediction >= 0)


if __name__ == "__main__":
    unittest.main()
