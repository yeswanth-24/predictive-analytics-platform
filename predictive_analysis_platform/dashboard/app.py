import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import sqlite3

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from config import DB_PATH, METRIC_NAME as DEFAULT_METRIC


# -----------------------------
# Database helpers
# -----------------------------
def get_connection():
    return sqlite3.connect(DB_PATH)


def load_history(metric_name):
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
        return None
    df["date"] = pd.to_datetime(df["date"])
    return df


def load_forecast(metric_name):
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
        return None
    df["target_date"] = pd.to_datetime(df["target_date"])
    return df


# -----------------------------
# Error metrics
# -----------------------------
def compute_error_metrics(history_df, forecast_df):
    merged = history_df.merge(
        forecast_df, left_on="date", right_on="target_date", how="inner"
    )
    if merged.empty:
        return None
    actual = merged["value"]
    predicted = merged["predicted_value"]
    mape = np.mean(np.abs((actual - predicted) / actual)) * 100
    rmse = np.sqrt(np.mean((actual - predicted) ** 2))
    return {"MAPE": mape, "RMSE": rmse}


# -----------------------------
# Chart helpers (matplotlib — Python 3.14 friendly)
# -----------------------------
def line_chart(x, y, *, color, label, ylabel):
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.plot(x, y, color=color, linewidth=2, label=label)
    ax.set_xlabel("Date")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left")
    fig.autofmt_xdate()
    fig.tight_layout()
    return fig


def combined_chart(history_df, forecast_df):
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.plot(history_df["date"], history_df["value"],
            color="#4C78A8", linewidth=2, label="History")
    ax.plot(forecast_df["target_date"], forecast_df["predicted_value"],
            color="#F58518", linewidth=2, linestyle="--", label="Forecast")
    ax.set_xlabel("Date")
    ax.set_ylabel("Value")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left")
    fig.autofmt_xdate()
    fig.tight_layout()
    return fig


# -----------------------------
# UI
# -----------------------------
st.set_page_config(
    page_title="Predictive Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Predictive Analytics Platform")
st.markdown("Historical metrics and ARIMA-based forecasts.")

st.sidebar.header("Configuration")
metric_name = st.sidebar.selectbox("Select Metric", [DEFAULT_METRIC], index=0)
horizon = st.sidebar.slider("Forecast Horizon (days)", 7, 90, 30)
auto_refresh = st.sidebar.checkbox("Auto-refresh", value=False)

history_df = load_history(metric_name)
forecast_df = load_forecast(metric_name)

if history_df is None:
    st.error("No historical data found. Run the ETL scripts first.")
    st.stop()
if forecast_df is None:
    st.error("No forecast data found. Run the forecasting script first.")
    st.stop()

forecast_df = forecast_df.head(horizon)


# -----------------------------
# Charts
# -----------------------------
st.subheader("Historical Data")
st.pyplot(
    line_chart(history_df["date"], history_df["value"],
               color="#4C78A8", label="History", ylabel="Value")
)

st.subheader("Forecast Data")
st.pyplot(
    line_chart(forecast_df["target_date"], forecast_df["predicted_value"],
               color="#F58518", label="Forecast", ylabel="Predicted Value")
)

st.subheader("Combined View")
st.pyplot(combined_chart(history_df, forecast_df))


# -----------------------------
# Error metrics
# -----------------------------
st.subheader("Error Metrics")
metrics = compute_error_metrics(history_df, forecast_df)
if metrics:
    col1, col2 = st.columns(2)
    col1.metric("MAPE (%)", f"{metrics['MAPE']:.2f}")
    col2.metric("RMSE", f"{metrics['RMSE']:.2f}")
else:
    st.info("Not enough overlapping data to compute error metrics.")


# -----------------------------
# Auto-refresh
# -----------------------------
if auto_refresh:
    st.rerun()
