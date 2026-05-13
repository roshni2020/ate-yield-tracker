"""
SQLite traceability store for ATE test records.
"""

import os
import sqlite3
from datetime import datetime

import pandas as pd

DB_PATH = "output/traceability.db"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS test_records (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    board_id      TEXT,
    board_type    TEXT,
    test_step     TEXT,
    result        TEXT,
    measurement   REAL,
    unit          TEXT,
    failure_class TEXT,
    timestamp     TEXT,
    ingested_at   TEXT
)
"""


def _get_conn(db_path: str = None) -> sqlite3.Connection:
    path = db_path or DB_PATH
    return sqlite3.connect(path)


def init_db(db_path: str = None) -> None:
    path = db_path or DB_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with _get_conn(path) as conn:
        conn.execute(CREATE_TABLE_SQL)
        conn.commit()


def insert_records(df: pd.DataFrame, db_path: str = None) -> None:
    path = db_path or DB_PATH
    ingested_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = []
    for _, row in df.iterrows():
        rows.append(
            (
                str(row.get("board_id", "")),
                str(row.get("board_type", "")),
                str(row.get("test_step", "")),
                str(row.get("result", "")),
                float(row["measurement"]) if pd.notna(row.get("measurement")) else None,
                str(row.get("unit", "")),
                str(row["failure_class"]) if pd.notna(row.get("failure_class")) else None,
                str(row.get("timestamp", "")),
                ingested_at,
            )
        )
    with _get_conn(path) as conn:
        conn.executemany(
            """
            INSERT INTO test_records
                (board_id, board_type, test_step, result, measurement,
                 unit, failure_class, timestamp, ingested_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()


def query_failure_trend(board_type: str = None, db_path: str = None) -> pd.DataFrame:
    path = db_path or DB_PATH
    sql = "SELECT * FROM test_records WHERE result = 'FAIL'"
    params = []
    if board_type:
        sql += " AND board_type = ?"
        params.append(board_type)
    with _get_conn(path) as conn:
        return pd.read_sql_query(sql, conn, params=params)
