CREATE TABLE IF NOT EXISTS raw_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    value REAL NOT NULL,
    category TEXT DEFAULT 'default',
    source TEXT DEFAULT 'synthetic'
);

CREATE TABLE IF NOT EXISTS daily_metrics (
    date TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    value REAL NOT NULL,
    PRIMARY KEY (date, metric_name)
);

CREATE TABLE IF NOT EXISTS models (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    metric_name TEXT NOT NULL,
    model_type TEXT NOT NULL,
    trained_at TEXT NOT NULL,
    params_json TEXT,
    artifact_path TEXT
);

CREATE TABLE IF NOT EXISTS forecasts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    metric_name TEXT NOT NULL,
    forecast_date TEXT NOT NULL,
    target_date TEXT NOT NULL,
    predicted_value REAL NOT NULL,
    model_id INTEGER,
    FOREIGN KEY (model_id) REFERENCES models(id)
);
