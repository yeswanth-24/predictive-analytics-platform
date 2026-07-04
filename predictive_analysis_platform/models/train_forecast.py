# train_forecast.py
# NOTE: despite the filename, this script RUNS the forecast using the
# latest trained ARIMA model and writes results to the forecasts table.
# Run forecast.py first to train.

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pickle
import sqlite3
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

from config import DB_PATH, METRIC_NAME


def get_latest_model():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, artifact_path
        FROM models
        WHERE metric_name = ?
        ORDER BY datetime(trained_at) DESC
        LIMIT 1
        """,
        (METRIC_NAME,),
    )
    row = cur.fetchone()
    conn.close()

    if row is None:
        raise RuntimeError(
            f"No trained model found for metric '{METRIC_NAME}'. "
            "Run `python models/forecast.py` first."
        )
    return row  # (model_id, artifact_path)


def load_model(artifact_path):
    try:
        with open(artifact_path, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        raise RuntimeError(
            f"Model artifact not found at {artifact_path}. "
            "Train a new model before forecasting."
        )


def save_forecasts(model_id, forecast_series) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    forecast_date = datetime.now(timezone.utc).date().isoformat()

    rows = [
        (
            METRIC_NAME,
            forecast_date,
            ts.date().isoformat(),
            float(val),
            model_id,
        )
        for ts, val in forecast_series.items()
    ]

    cur.executemany(
        """
        INSERT INTO forecasts
        (metric_name, forecast_date, target_date, predicted_value, model_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        rows,
    )

    conn.commit()
    conn.close()


def main(horizon_days: int = 30) -> None:
    print("Loading latest model...")
    model_id, artifact_path = get_latest_model()

    print(f"Using model_id={model_id}, artifact={artifact_path}")
    model = load_model(artifact_path)

    print(f"Generating {horizon_days}-day forecast...")
    forecast_log = model.forecast(steps=horizon_days)

    # model.forecast() returns a pandas Series with its own date index.
    # Pull the raw values so we can reindex onto our own date range
    # without pandas turning the values into NaN via alignment.
    forecast = np.exp(np.asarray(forecast_log, dtype=float))

    start_date = datetime.now(timezone.utc).date() + timedelta(days=1)
    index = pd.date_range(start=start_date, periods=horizon_days, freq="D")
    forecast_series = pd.Series(forecast, index=index)

    print("Saving forecasts to database...")
    save_forecasts(model_id, forecast_series)

    print(f"Saved {horizon_days} forecast points for {METRIC_NAME}.")


if __name__ == "__main__":
    main()
