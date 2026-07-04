# forecast.py
# NOTE: despite the filename, this script TRAINS the ARIMA model and writes
# it to disk + the models table. The script that runs the forecast is
# train_forecast.py (also misnamed). Run order:
#   python models/forecast.py        # train
#   python models/train_forecast.py  # forecast

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import os
import pickle

import numpy as np
import pandas as pd
import sqlite3
from statsmodels.tsa.arima.model import ARIMA

from config import DB_PATH, ARTIFACT_DIR, METRIC_NAME
from models.registry import save_model_metadata

os.makedirs(ARTIFACT_DIR, exist_ok=True)


def load_series():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(
        """
        SELECT date, value
        FROM daily_metrics
        WHERE metric_name = ?
        ORDER BY date
        """,
        conn,
        params=(METRIC_NAME,),
    )
    conn.close()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["date", "value"])

    df = df.set_index("date").sort_index()
    series = df["value"].asfreq("D")
    series = series.ffill().bfill()

    # Log transform for stability — forecast script applies np.exp() inverse.
    series = np.log(series)

    return series


def train_arima(series, order=(1, 1, 1)):
    model = ARIMA(
        series,
        order=order,
        enforce_stationarity=False,
        enforce_invertibility=False,
    )
    return model.fit()


def main():
    series = load_series()
    model = train_arima(series)

    artifact_path = ARTIFACT_DIR / f"{METRIC_NAME}_arima.pkl"
    with open(artifact_path, "wb") as f:
        pickle.dump(model, f)

    params = {"order": model.model_orders}

    model_id = save_model_metadata(
        metric_name=METRIC_NAME,
        model_type="ARIMA",
        params=params,
        artifact_path=artifact_path,
    )

    print(
        f"Trained ARIMA model for {METRIC_NAME}, "
        f"model_id={model_id}, saved to {artifact_path}"
    )


if __name__ == "__main__":
    main()
