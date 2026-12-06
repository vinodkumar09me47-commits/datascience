# Truck Predictive Maintenance

End-to-end Data Science portfolio project predicting component failure within seven days using synthetic truck telemetry. Not validated for real fleet operations.

## Architecture

Telemetry generator → PostgreSQL → EDA → temporal features → model training and tuning → held-out evaluation → MLflow → authenticated FastAPI inference → offline drift analysis.

## Repository layout

- app/ — API, database, authentication and inference
- scripts/ — synthetic data generation and ingestion
- notebooks/ — 12 sequential ML lifecycle notebooks
- docs/ — data pipeline documentation
- .github/ — contribution templates
- data/, models/, reports/ — generated local artifacts (ignored)

## Local setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install jupyterlab matplotlib seaborn mlflow
```

Create PostgreSQL database datascience and non-admin login ds_app with CONNECT and schema USAGE/CREATE. Copy .env.example to .env if absent and populate settings. Generate JWT_SECRET with python -c "import secrets; print(secrets.token_hex(32))". Never commit credentials.

Run python -m jupyterlab and execute notebooks 01–12 in order. The model bundle is generated locally in models/selected_model.joblib. Chronological splits and seven-day purge gaps reduce leakage; preprocessing is fitted on training data. Model selection uses validation average precision and F2 threshold selection. Final evaluation uses held-out test data.

Start the API with python -m uvicorn app.main:app --reload and open http://127.0.0.1:8000/docs. Register, authorize, verify GET /me, then submit the complete JSON from notebook 11 to POST /predict. Tokens expire after 15 minutes. The endpoint expects engineered features, not raw telemetry.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for branches, commits and pull requests. See [CHANGELOG.md](CHANGELOG.md) for changes.

## Limitations and roadmap

Synthetic data only; scores are not calibrated probabilities. Monitoring is offline. Open registration, no rate limits, roles, migrations or token revocation. Automated tests, CI, reproducible dependency locking, raw telemetry inference, hardened deployment and AWS hosting remain future work. Do not expose the demo publicly without security hardening. Load only trusted model artifacts.
