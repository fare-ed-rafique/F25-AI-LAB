"""Tests for Lab 11 regression training, evaluation, and model persistence."""

import tempfile
import unittest
from pathlib import Path

import joblib
import pandas as pd

from lab11_model_evaluation import (
    TARGET_COLUMN,
    evaluate_regression,
    load_processed_dataset,
    run,
    train_evaluate_save,
)


class Lab11ModelTests(unittest.TestCase):
    def test_lab10_processed_data_is_numeric_and_keeps_quality_target(self):
        frame = load_processed_dataset()
        self.assertEqual(frame.shape, (5320, 14))
        self.assertIn(TARGET_COLUMN, frame.columns)
        self.assertEqual(frame[TARGET_COLUMN].dtype, "int64")
        self.assertFalse(frame.isna().any().any())
        self.assertTrue(
            all(
                pd.api.types.is_numeric_dtype(frame[column])
                for column in frame.columns
            )
        )

    def test_regression_metrics_require_nonempty_aligned_predictions(self):
        metrics = evaluate_regression(
            pd.Series([3.0, 5.0, 7.0]), [4.0, 5.0, 6.0]
        )
        self.assertAlmostEqual(metrics["mae"], 2 / 3)
        self.assertAlmostEqual(metrics["mse"], 2 / 3)
        self.assertAlmostEqual(metrics["rmse"], (2 / 3) ** 0.5)
        self.assertAlmostEqual(metrics["r_squared"], 0.75)
        with self.assertRaisesRegex(ValueError, "empty test set"):
            evaluate_regression(pd.Series([], dtype=float), [])
        with self.assertRaisesRegex(ValueError, "equal lengths"):
            evaluate_regression(pd.Series([1.0, 2.0]), [1.0])

    def test_training_saves_reloadable_model_metrics_and_test_predictions(self):
        frame = load_processed_dataset()
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            metrics, predictions, model_path = train_evaluate_save(frame, output_dir)
            bundle = joblib.load(model_path)
            model = bundle["model"]
            reloaded_predictions = model.predict(
                frame.loc[predictions["source_row_index"], bundle["feature_columns"]]
            )

            self.assertEqual(len(predictions), 1064)
            self.assertEqual(bundle["target"], TARGET_COLUMN)
            self.assertEqual(bundle["test_size"], 0.2)
            self.assertEqual(bundle["random_state"], 42)
            self.assertEqual(len(bundle["feature_columns"]), 13)
            self.assertAlmostEqual(
                float(reloaded_predictions[0]),
                float(predictions["predicted_quality"].iloc[0]),
            )
            self.assertTrue(all(value >= 0 for value in metrics.values() if value != metrics["r_squared"]))
            self.assertTrue((output_dir / "evaluation_metrics.json").is_file())
            self.assertTrue((output_dir / "test_predictions.csv").is_file())
            self.assertTrue((output_dir / "training_output.txt").is_file())

    def test_run_rejects_non_numeric_features(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            csv_path = Path(temporary_directory) / "bad.csv"
            pd.DataFrame(
                {"feature": ["red", "white", "red", "white", "red"], "quality": [1, 2, 3, 4, 5]}
            ).to_csv(csv_path, index=False)
            with self.assertRaisesRegex(ValueError, "all processed features must be numeric"):
                load_processed_dataset(csv_path)


if __name__ == "__main__":
    unittest.main()
