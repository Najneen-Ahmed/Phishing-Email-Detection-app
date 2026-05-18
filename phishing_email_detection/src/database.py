"""SQLite persistence for classification logs."""
from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Dict, List

DEFAULT_DB = Path(__file__).resolve().parents[1] / "data" / "phishing_logs.db"


def get_connection(db_path: str | Path = DEFAULT_DB) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(db_path)


def init_db(db_path: str | Path = DEFAULT_DB) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS classification_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                subject TEXT,
                sender TEXT,
                prediction TEXT,
                phishing_probability REAL,
                risk_score REAL,
                risk_level TEXT,
                indicators TEXT
            )
            """
        )
        conn.commit()


def insert_log(result: Dict[str, object], db_path: str | Path = DEFAULT_DB) -> None:
    init_db(db_path)
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO classification_logs
            (subject, sender, prediction, phishing_probability, risk_score, risk_level, indicators)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result.get("subject", ""),
                result.get("sender", ""),
                result.get("prediction", ""),
                float(result.get("phishing_probability", 0.0)),
                float(result.get("risk_score", 0.0)),
                result.get("risk_level", ""),
                "; ".join(result.get("indicators", [])),
            ),
        )
        conn.commit()


def fetch_recent_logs(limit: int = 20, db_path: str | Path = DEFAULT_DB) -> List[Dict[str, object]]:
    init_db(db_path)
    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM classification_logs ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]
