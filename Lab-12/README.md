# Lab 12: Flask Wine Quality Web Application

Lab 12 packages the Lab 11 Random Forest regression model behind a single-page
Flask interface. The app loads `model.pkl` once, accepts all 13 model features,
maps the red/white radio choice to `color_red` and `color_white`, and displays
an estimated numeric wine-quality score.

## Setup and run

From the repository root:

```powershell
python -m pip install -r Lab-12/requirements.txt
python Lab-12/app.py
```

Open `http://127.0.0.1:5000/`.

Run the tests:

```powershell
python -m unittest discover -s Lab-12 -p "test_*.py" -v
```

## Model and validation

The app loads the joblib bundle copied from
[Lab-11/wine_quality_random_forest.joblib](../Lab-11/wine_quality_random_forest.joblib)
as [model.pkl](./model.pkl). It validates that every numeric value is present,
numeric, finite, and within the observed range in the processed Lab 10 dataset.
Missing color selection is also rejected.

The submission files include [AI_AGENT_PROMPT.txt](./AI_AGENT_PROMPT.txt),
[test_results.txt](./test_results.txt), and
[running_page.png](./running_page.png). The test evidence covers two valid
predictions and one invalid input.
