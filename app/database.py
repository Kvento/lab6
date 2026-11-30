import sqlite3
from pathlib import Path

DB_PATH = Path("plants.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS plants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                watering_interval_days INTEGER NOT NULL,
                last_watered TEXT NOT NULL,
                next_watering TEXT NOT NULL
            )
            """
        )
        connection.commit()
