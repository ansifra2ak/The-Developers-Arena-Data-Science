# Operations and testing
Use Python 3.11–3.13 recommended, VS Code, internet for package installation. From project root run `python3 run.py`. The launcher creates a virtual environment and retrains to avoid incompatible serialized models. It executes notebooks and tests before starting local-only servers. Ctrl+C stops both servers. Close older Task 3 dashboards before starting to avoid port 8501 conflicts.

Manual commands (optional): `.venv/bin/python main.py`, `.venv/bin/python scripts/build_notebooks.py`, `.venv/bin/python -m pytest -q`, `.venv/bin/python -m uvicorn app.api:app --port 8000`, `.venv/bin/python -m streamlit run app/dashboard.py`.

If installation fails, verify Python version and network; if port occupied stop the old server. If model loading fails, retrain with the same interpreter. If invalid input, follow metadata bounds; avoid extrapolation. Do not load untrusted Joblib files. For deployment beyond localhost add authentication, request limits, environment pins, logging, model monitoring and representative external validation.

Testing: dataset schema, unique identifiers, feature transformation, disjoint split, algorithm count, CV-based selection, persistence, numeric and category validation, API response parity, invalid requests, health endpoint. See reports/test_results.txt. Streamlit runtime should be verified on the user's Mac. Retrain and rerun tests whenever data or code changes; increment model version for new releases and retain metadata. Monitor incoming distribution shifts and errors against verified sale prices if ever deployed.
