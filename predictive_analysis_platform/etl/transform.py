import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import sqlite3
import pandas as pd

from config import DB_PATH, METRIC_NAME


def transform():
    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql("SELECT * FROM raw_events", conn)
    df["date"] = pd.to_datetime(df["timestamp"]).dt.date

    daily = (
        df.groupby("date")["value"]
        .sum()
        .reset_index()
    )
    daily["metric_name"] = METRIC_NAME

    # NOTE: replace wipes daily_metrics each run. Fine for the synthetic
    # flow; switch to append + upsert if you wire up real incremental data.
    daily.to_sql("daily_metrics", conn, if_exists="replace", index=False)
    conn.close()

    print(f"Transformed {len(daily)} daily rows into daily_metrics.")


if __name__ == "__main__":
    transform()
