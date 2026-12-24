"""Tests for Lab 9 CSV loading and prediction-column inspection."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from lab9_data_loading import (
    DATASET_PATH,
    TARGET_COLUMN,
    describe_prediction_task,
    load_dataset,
)


class DatasetLoadingTests(unittest.TestCase):
    def test_bundled_csv_loads_and_has_prediction_target(self):
        frame = load_dataset()
        summary = describe_prediction_task(frame)
        self.assertEqual(summary["target"], "quality")
        self.assertIn("alcohol", summary["features"])
        self.assertNotIn(TARGET_COLUMN, summary["features"])
        self.assertEqual(summary["shape"], frame.shape)
        self.assertEqual(frame.shape, (6497, 13))
        self.assertEqual(DATASET_PATH.name, "wine_quality.csv")

    def test_empty_frame_and_missing_target_are_rejected(self):
        with self.assertRaises(ValueError):
            describe_prediction_task(pd.DataFrame())
        with self.assertRaisesRegex(ValueError, "target column"):
            describe_prediction_task(pd.DataFrame({"feature": [1, 2]}))

    def test_missing_csv_is_reported(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            missing_path = Path(temporary_directory) / "missing.csv"
            with self.assertRaises(FileNotFoundError):
                load_dataset(missing_path)

    def test_empty_and_duplicate_header_csvs_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            empty_path = Path(temporary_directory) / "empty.csv"
            empty_path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no header"):
                load_dataset(empty_path)

            duplicate_path = Path(temporary_directory) / "duplicate.csv"
            duplicate_path.write_text("feature,feature\n1,2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate column"):
                load_dataset(duplicate_path)


if __name__ == "__main__":
    unittest.main()
