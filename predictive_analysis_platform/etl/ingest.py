import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import sqlite3
import pandas as pd

from config import DB_PATH, DATA_RAW_CSV


def ingest():
    if not DATA_RAW_CSV.exists():
        raise FileNotFoundError(
            f"Synthetic CSV not found at {DATA_RAW_CSV}. "
            "Run `python data/generate_synthetic.py` first."
        )

    df = pd.read_csv(DATA_RAW_CSV)
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("raw_events", conn, if_exists="append", index=False)
    conn.close()

    print(f"Ingested {len(df)} rows into raw_events.")


if __name__ == "__main__":
    ingest()
