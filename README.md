# Task 4 | Intelligent Real Estate Price Prediction
Developers Arena Machine Learning Fundamentals — Option 1. Predict property prices for educational preliminary pricing using the supplied 300-row dataset. No claims of validated market valuations.

## Quick start (Mac / VS Code)
1. Extract the project and open the folder in VS Code. Stop the Task 3 dashboard if it is still running.
2. Open a terminal and run `python3 run.py`. Python 3.11–3.13 recommended. No API key needed.
3. The launcher installs dependencies, trains models, creates evaluation reports and executed notebooks, runs tests and launches two local servers. Open http://127.0.0.1:8501 for the dashboard and http://127.0.0.1:8000/docs for the prediction API. Stop with Ctrl+C.

## Approach
Six input features, target Price; unique property identifier excluded. 80/20 split (240 training and 60 holdout); five-fold training-only CV and hyperparameter tuning for model selection. Compare dummy baseline, linear regression, ridge, decision tree, random forest and gradient boosting; five regressors evaluated with and without engineered features. Metrics: MAE, MSE, RMSE, R². Permutation importance on the held-out set. No holdout-driven selection. Persist full fitted pipeline and metadata with version and dataset hash.

## Results and documentation
- [Evaluation report](reports/evaluation_report.md) answers all five required questions.
- [Model comparison](reports/model_comparison.csv), [feature importance](reports/feature_importance.csv), [test evidence](reports/test_results.txt).
- [Data dictionary](data/data_dictionary.md), [architecture](docs/architecture.md), [API](docs/api.md), [operations and deployment](docs/operations.md), [submission checklist](docs/submission.md).
- `notebooks/` contains executed EDA, feature engineering, training and evaluation notebooks; `models/` includes the fitted versioned model and metadata.

## Limitations
Data provenance, currency and measurement units are unspecified; 300 rows are too few to establish general market reliability. No causal claims or external validation. Restrict inputs to observed bounds. Feature importance is model-specific. All prices are source units. Source: internship-provided house_prices.csv; confirm redistribution permission before public publication.

## Runtime verification
Automated tests and model training were executed during packaging. The local Streamlit dashboard must be tested on your Mac; no screenshots have been fabricated. Add genuine screenshots before submission.
## Project Screenshots

- [All 15 project screenshots](screenshots/)
- [Model evaluation report](reports/evaluation_report.md)
- [Automated test results](reports/test_results.txt)
- [System architecture](docs/architecture.md)
- [API documentation](docs/api.md)