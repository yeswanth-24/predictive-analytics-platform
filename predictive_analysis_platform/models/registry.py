import json
import sqlite3
from datetime import datetime, timezone

from config import DB_PATH


def save_model_metadata(metric_name, model_type, params, artifact_path) -> int:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO models (metric_name, model_type, trained_at, params_json, artifact_path)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            metric_name,
            model_type,
            datetime.now(timezone.utc).isoformat(),
            json.dumps(params),
            str(artifact_path),
        ),
    )
    conn.commit()
    model_id = cur.lastrowid
    conn.close()
    return model_id
