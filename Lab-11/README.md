# Lab 11: Data Splitting, Model Training and Evaluation

Lab 11 uses the same processed UCI Wine Quality data and numeric `quality`
target from Lab 10. Since the target is numeric, this is a **regression** task.
The script uses one reproducible 80/20 split (`random_state=42`), trains a
`RandomForestRegressor` on training rows only, and reports MAE, MSE, RMSE, and
R-squared for the held-out test rows. It does not tune parameters against the
test set.

## Setup and run

From the repository root:

```powershell
python -m pip install -r Lab-11/requirements.txt
python Lab-11/lab11_model_evaluation.py
python -m unittest discover -s Lab-11 -p "test_*.py" -v
```

The script reads `Lab-10/wine_quality_processed.csv`; run the Lab 10 processing
script first if that file is missing. To use a different processed CSV or
output folder:

```powershell
python Lab-11/lab11_model_evaluation.py --csv PATH --output-dir OUTPUT_FOLDER
```

Generated submission evidence:

- `wine_quality_random_forest.joblib` - saved model and its target/feature/split
  metadata.
- `evaluation_metrics.json` - task, estimator, split sizes, held-out metrics,
  and successful reload-verification status.
- `test_predictions.csv` - original processed row index, actual score,
  predicted score, and absolute error for each test record.
- `training_output.txt` - readable metrics, interpretation, limitation, and
  reload-verification result.

The saved model is immediately loaded again and its predictions are compared
with the first test predictions. The test set contains 1,064 records; the
training set contains 4,256 records.

## Metric interpretation and limitation

- **MAE** is the average absolute error in quality-score points.
- **MSE** averages squared errors; **RMSE** is its square root and is back in
  quality-score points, with larger errors having more influence.
- **R-squared** compares predictions to the test-set-mean baseline; it can be
  negative if the model performs worse than that baseline.

This is one held-out split, not a guarantee of future performance. The target
scores are concentrated at 5 and 6 and rare scores have few examples, so
performance on those scores may be uncertain. Cross-validation and additional
representative data would give a more robust assessment. Metrics here are for
the test set, not training accuracy.

## Viva note

I separated `quality` from the 13 numeric input features, held out 20% of the
processed data, and fit a random forest regressor only on the remaining 80%.
Because `quality` is numeric, I used regression metrics rather than
classification accuracy. I saved the estimator with its feature names and
confirmed that loading it again produces the same predictions for the held-out
rows.
