# config.py
# Centralized paths so scripts work from any cwd.

from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "finance.db"
DATA_RAW = ROOT / "data" / "raw"
DATA_RAW_CSV = DATA_RAW / "events.csv"
ARTIFACT_DIR = ROOT / "models" / "artifacts"

METRIC_NAME = "operational_load"
