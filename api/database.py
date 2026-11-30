import sqlite3
from typing import Any
from config import DB_PATH, TABLE_NAME


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sensorId TEXT NOT NULL,
                value REAL NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )
        conn.commit()


def insert_reading(sensor_id: str, value: float, timestamp: str) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            f"""
            INSERT INTO {TABLE_NAME} (sensorId, value, timestamp)
            VALUES (?, ?, ?)
            """,
            (sensor_id, value, timestamp),
        )
        conn.commit()
        return int(cursor.lastrowid)


def fetch_readings(limit: int = 100, sensor_id: str | None = None) -> list[dict[str, Any]]:
    query = f"SELECT id, sensorId, value, timestamp FROM {TABLE_NAME}"
    params: list[Any] = []

    if sensor_id:
        query += " WHERE sensorId = ?"
        params.append(sensor_id)

    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    return [dict(row) for row in rows]