# Synthetic truck telemetry pipeline

Run from repository root:
```powershell
.venv\Scripts\python.exe -m scripts.generate_data
.venv\Scripts\python.exe -m scripts.ingest_data
```

100 trucks, 1000 six-hour observations per truck, seed 42 by default. Temperature (C), pressure (psi), vibration (simulated arbitrary units), RPM, mileage (km), coolant (C), voltage (V), service age (days). Values are simulated and not calibrated to real trucks. Missing readings and anomalies are injected. Failure events are generated from latent wear, which resets after failure or service. Labels indicate an event in the following 28 observations; the current event is excluded, and rows with a current failure have null labels. An extra 28 simulated observations supply the final label horizon but are not exported. Never use failure_event or failure_next_7_days as predictors; exclude current failure rows. Use chronological splits with a seven-day gap and consider held-out trucks. No real-world performance claims are justified.

Ingestion uses PostgreSQL COPY into a temporary table and inserts with a composite primary key, skipping existing keys. A different seed will not replace existing rows; use a separate database for alternate simulations. No destructive operation is performed. The script creates the table if absent. Database credentials remain in .env.
