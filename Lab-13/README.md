# Lab 13: Titanic Machine Learning Revision

Lab 13 revises the complete machine-learning workflow using the public Titanic
training dataset. It loads and inspects `train.csv`, applies pipeline-based
preprocessing, compares four classifiers on one held-out stratified split, saves
the best pipeline, and provides a Flask prediction application.

## Dataset source

- Kaggle Titanic competition: https://www.kaggle.com/c/titanic/data
- Reproducible CSV mirror used here:
  https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv
- The file is saved locally as [train.csv](./train.csv).

## Setup and run

```powershell
python -m pip install -r Lab-13/requirements.txt
python Lab-13/lab13_titanic_ml.py
python -m unittest discover -s Lab-13 -p "test_*.py" -v
python Lab-13/app.py
```

Open `http://127.0.0.1:5000/`.

## Results

Actual run results:

| Model | Test accuracy |
|---|---:|
| Decision Tree | 0.8156 |
| Random Forest | 0.8156 |
| SVM | 0.8156 |
| Logistic Regression | 0.8045 |

The held-out split contains 179 test rows and 712 training rows. Three models
tied for the highest accuracy. The reproducible alphabetical tie-break selected
Decision Tree and saved [titanic_best_pipeline.joblib](./titanic_best_pipeline.joblib).

Preprocessing is contained in every saved pipeline. Numeric features use median
imputation and standard scaling; `Sex` and `Embarked` use most-frequent
imputation and one-hot encoding. It is fitted only on training rows, preventing
preprocessing leakage into the held-out test.

## Evidence

- [EDA and preprocessing report](./eda_preprocessing_report.txt)
- [Model comparison](./model_comparison.json)
- [Test predictions](./test_predictions.csv)
- [AI-agent prompt](./AI_AGENT_PROMPT.txt)
- [Test results](./test_results.txt)
- [Running app screenshot](./running_page.png)

Accuracy is only one measure. The historical dataset reflects social and
sampling biases, and a single split may not represent future passengers.
