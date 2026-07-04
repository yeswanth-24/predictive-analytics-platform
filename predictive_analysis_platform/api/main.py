import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import sqlite3
import pandas as pd
from fastapi import FastAPI, HTTPException

from config import DB_PATH, METRIC_NAME

app = FastAPI(
    title="Predictive Analytics Platform",
    description="API for historical metrics and ARIMA-based forecasts",
    version="1.0.0",
)


def get_connection():
    return sqlite3.connect(DB_PATH)


@app.get("/metrics/{metric_name}/history")
def get_history(metric_name: str):
    """Return historical daily metrics for a given metric."""
    conn = get_connection()
    df = pd.read_sql(
        """
        SELECT date, value
        FROM daily_metrics
        WHERE metric_name = ?
        ORDER BY date
        """,
        conn,
        params=(metric_name,),
    )
    conn.close()

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail=f"No historical data found for metric '{metric_name}'.",
        )

    return {
        "metric": metric_name,
        "count": len(df),
        "history": df.to_dict(orient="records"),
    }


@app.get("/metrics/{metric_name}/forecast")
def get_forecast(metric_name: str, horizon: int = 30):
    """Return stored forecasts for a given metric."""
    conn = get_connection()
    df = pd.read_sql(
        """
        SELECT target_date, predicted_value
        FROM forecasts
        WHERE metric_name = ?
        ORDER BY target_date
        """,
        conn,
        params=(metric_name,),
    )
    conn.close()

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail=(
                f"No forecast data found for metric '{metric_name}'. "
                "Run the forecasting script first."
            ),
        )

    df = df.head(horizon)
    return {
        "metric": metric_name,
        "horizon": horizon,
        "forecast": df.to_dict(orient="records"),
    }


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "API is running"}
