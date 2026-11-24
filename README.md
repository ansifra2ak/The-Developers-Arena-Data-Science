# Task 5 — Retail Sales Forecasting & Demand Intelligence
Developers Arena, Option 2: Time Series Specialization. Forecast aggregate daily recorded supermarket totals from the provided historical transactions, for an educational inventory and staffing planning demonstration. Not a verified current-market forecast.

## Quick start
Python 3.12 is required. From the project root on Mac: `source .venv/bin/activate` then `python run.py`. This installs requirements, trains all six models, executes four notebooks, runs tests and starts the API and dashboard. Dashboard: http://127.0.0.1:8502. API: http://127.0.0.1:8001/docs. Ctrl+C stops both. CPU is sufficient; results depend on actual local execution.

Docker (stop local servers first): `docker compose up --build`. Training service completes first, then API and dashboard start. Run `python scripts/benchmark.py` from the host for local HTTP performance evidence. Stop with `docker compose down`. Do not run local and Docker training simultaneously because outputs share paths.

## Method
Aggregate recorded Total by date; forward-fill missing days for model inputs only, exclude unknown actuals from scores. Chronological 70/15/15 partitions; fixed-origin recursive predictions for validation and held-out testing. Compare naive, weekly seasonal naive, ARIMA, random forest, LSTM and GRU; choose by validation RMSE, then refit on all data for a 30-day historical forecast. Neural networks use training-only scaling and fixed hyperparameters. No annual seasonal claims with a single year. No current forecast or uncertainty guarantee.

## Evidence
Generated locally: `reports/model_comparison.csv`, `reports/evaluation.md`, `reports/test_results.txt`, `reports/api_benchmark.json`, `models/metadata.json`, `notebooks/`, `visualizations/`. Capture real screenshots in `screenshots/`. See [architecture](docs/architecture.md), [API](docs/api.md), [operations](docs/operations.md), [data dictionary](data/data_dictionary.md), [monitoring](monitoring/README.md).

## Limitations
Recorded totals disagree with many invoice calculations, currency unknown. Dataset is historical and small. Do not treat predictions as audited revenue or current demand. Confirm redistribution permission before public GitHub upload. API serves a cached versioned forecast; real drift monitoring requires subsequently observed outcomes. Docker image and deep-learning runtime must be verified on the target Mac. No cloud deployment, production SLA or fabricated performance claims.
## Project Execution Evidence

- [All project screenshots](screenshots/)
- [Trained forecasting model](models/)
- [Evaluation and benchmark reports](reports/)
- [Executed Jupyter notebooks](notebooks/)
- [System architecture](docs/architecture.md)
- [API documentation](docs/api.md)
- [Deployment and operations guide](docs/operations.md)