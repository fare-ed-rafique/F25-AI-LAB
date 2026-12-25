"""Tests for Lab 10 EDA and preprocessing."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from lab10_eda_preprocessing import (
    TARGET_COLUMN,
    build_eda_summary,
    load_dataset,
    preprocess_dataset,
    save_quality_plot,
)


class Lab10EdaTests(unittest.TestCase):
    def test_lab9_dataset_has_expected_quality_issues_and_target(self):
        frame = load_dataset()
        summary = build_eda_summary(frame)
        self.assertEqual(frame.shape, (6497, 13))
        self.assertEqual(TARGET_COLUMN, "quality")
        self.assertIn("Exact duplicate rows: 1177", summary)
        self.assertIn("Total missing values: 0", summary)
        self.assertIn("color:", summary)

    def test_preprocessing_removes_duplicates_fills_features_and_encodes_categories(self):
        frame = pd.DataFrame(
            {
                "alcohol": [10.0, 10.0, None, 12.0],
                "color": ["red", "red", "white", None],
                "quality": [5, 5, 6, 7],
            }
        )
        cleaned, decisions = preprocess_dataset(frame)
        self.assertEqual(len(cleaned), 3)
        self.assertEqual(cleaned["alcohol"].tolist(), [10.0, 11.0, 12.0])
        self.assertEqual(cleaned["color_red"].tolist(), [1, 0, 1])
        self.assertEqual(cleaned["color_white"].tolist(), [0, 1, 0])
        self.assertEqual(cleaned["quality"].tolist(), [5, 6, 7])
        self.assertFalse(cleaned.isna().any().any())
        self.assertTrue(any("exact duplicate rows" in item for item in decisions))
        self.assertTrue(any("median" in item for item in decisions))
        self.assertTrue(any("mode" in item for item in decisions))

    def test_missing_target_rows_are_dropped_instead_of_imputed(self):
        frame = pd.DataFrame(
            {"alcohol": [10.0, 12.0], "color": ["red", "white"], "quality": [5, None]}
        )
        cleaned, decisions = preprocess_dataset(frame)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned["quality"].tolist(), [5])
        self.assertTrue(any("missing target" in item for item in decisions))

    def test_invalid_non_integer_target_is_rejected(self):
        frame = pd.DataFrame(
            {"alcohol": [10.0], "color": ["red"], "quality": [5.5]}
        )
        with self.assertRaisesRegex(ValueError, "integer values"):
            preprocess_dataset(frame)

    def test_plot_is_written(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            plot_path = Path(temporary_directory) / "quality.png"
            save_quality_plot(load_dataset(), plot_path)
            self.assertTrue(plot_path.is_file())
            self.assertGreater(plot_path.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
