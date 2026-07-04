import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import os
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from config import DATA_RAW, DATA_RAW_CSV


def generate_synthetic_data(days: int = 365) -> None:
    start = datetime.now() - timedelta(days=days)
    dates = [start + timedelta(days=i) for i in range(days)]

    trend = np.linspace(50, 150, days)
    seasonality = 20 * np.sin(np.linspace(0, 12 * np.pi, days))
    noise = np.random.normal(0, 5, days)

    values = trend + seasonality + noise

    df = pd.DataFrame({
        "timestamp": dates,
        "value": values,
        "category": "operational",
        "source": "synthetic",
    })

    os.makedirs(DATA_RAW, exist_ok=True)
    df.to_csv(DATA_RAW_CSV, index=False)
    print(f"Synthetic dataset created at {DATA_RAW_CSV}")


if __name__ == "__main__":
    generate_synthetic_data()
