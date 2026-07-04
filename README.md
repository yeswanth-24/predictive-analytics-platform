# Predictive Analytics Platform

A small end-to-end time-series forecasting pipeline: generate synthetic events, ETL them into a SQLite warehouse, fit an ARIMA model, persist forecasts to a `forecasts` table, and expose everything through a FastAPI service plus a Streamlit dashboard.

## Pipeline

```
generate_synthetic.py  ->  data/raw/events.csv
                                |
                                v
                          etl/ingest.py        ->  raw_events table
                                |
                                v
                         etl/transform.py      ->  daily_metrics table
                                |
                                v
                       models/forecast.py      ->  models/artifacts/*.pkl + models table   (TRAINS)
                                |
                                v
                    models/train_forecast.py   ->  forecasts table                          (FORECASTS)
                                |
                                v
                  api/main.py  +  dashboard/app.py
```

> Heads up — the two model scripts are named the wrong way around historically. `models/forecast.py` *trains* the model; `models/train_forecast.py` *runs* the forecast. The README and inline docstrings call this out so you don't have to guess.

## Repo layout

```
predictive_analysis_platform/
├── config.py                Centralized paths + metric name
├── requirements.txt
├── data/
│   ├── generate_synthetic.py    Creates data/raw/events.csv (gitignored)
│   └── raw/                     Output of generator (gitignored)
├── db/
│   └── schema.sql               Tables: raw_events, daily_metrics, models, forecasts
├── etl/
│   ├── ingest.py                CSV -> raw_events
│   └── transform.py             raw_events -> daily_metrics (replaces each run)
├── models/
│   ├── registry.py              Inserts model metadata into the models table
│   ├── forecast.py              [Trainer]  ARIMA(1,1,1), log-transform, save .pkl
│   ├── train_forecast.py        [Forecaster]  Loads latest model, writes 30-day forecast
│   └── artifacts/               Trained pickles (gitignored)
├── api/
│   └── main.py                  FastAPI: /metrics/{name}/history, /forecast, /health
└── dashboard/
    └── app.py                   Streamlit + Altair: history, forecast, combined, MAPE/RMSE
```

## Quick start

```bash
cd predictive_analysis_platform

python -m venv .venv
```

Activate the venv:

```bash
# macOS / Linux / Git Bash / WSL
source .venv/bin/activate

# Windows Command Prompt
.venv\Scripts\activate.bat

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install deps and seed the database:

```bash
pip install -r requirements.txt

# 1. Initialize schema (one-off)
#    The `sqlite3` CLI isn't bundled on Windows; the Python one-liner below
#    works on every platform.
python -c "import sqlite3; conn=sqlite3.connect('finance.db'); conn.executescript(open('db/schema.sql').read()); conn.close(); print('schema ready')"

# 2. Generate synthetic data + load it
python data/generate_synthetic.py
python etl/ingest.py
python etl/transform.py

# 3. Train the ARIMA model
python models/forecast.py

# 4. Produce forecasts
python models/train_forecast.py
```

Now run the API and dashboard (separate terminals, same venv):

```bash
# Terminal A
uvicorn api.main:app --reload --port 8000

# Terminal B
streamlit run dashboard/app.py
```

API endpoints:

- `GET  /health`
- `GET  /metrics/operational_load/history`
- `GET  /metrics/operational_load/forecast?horizon=30`

Dashboard opens on `http://localhost:8501`.

## Notes

- `finance.db` is gitignored. Recreate from `db/schema.sql` whenever you start fresh.
- `etl/transform.py` uses `if_exists="replace"`, so every run wipes `daily_metrics` and rebuilds from `raw_events`. That's intentional for the synthetic flow. For real incremental data swap this for an upsert.
- `models/forecast.py` log-transforms the series before fitting; `models/train_forecast.py` applies `np.exp` to invert. Keep that paired if you swap models.
- The dashboard metric picker is currently hardcoded to `operational_load` because that's the only metric the ETL produces. Add more `metric_name` values in `transform.py` and the dropdown can extend.

## License

[MIT](LICENSE)
