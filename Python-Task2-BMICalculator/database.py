
import sqlite3
from pathlib import Path
from datetime import datetime
from contextlib import closing

DB_NAME = Path(__file__).resolve().parent / "bmi_records.db"


def create_database():
    with closing(sqlite3.connect(DB_NAME)) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS bmi_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    weight REAL NOT NULL,
                    height REAL NOT NULL,
                    bmi REAL NOT NULL,
                    category TEXT NOT NULL,
                    date TEXT NOT NULL
                )
            """)


def save_record(name, weight, height, bmi, category):
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with closing(sqlite3.connect(DB_NAME)) as conn:
        with conn:
            conn.execute("""
                INSERT INTO bmi_records
                (name, weight, height, bmi, category, date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, weight, height, bmi, category, date))


def get_records(name=None):
    with closing(sqlite3.connect(DB_NAME)) as conn:
        if name:
            cursor = conn.execute("""
                SELECT * FROM bmi_records
                WHERE name = ? COLLATE NOCASE
                ORDER BY date DESC, id DESC
            """, (name,))
        else:
            cursor = conn.execute("""
                SELECT * FROM bmi_records
                ORDER BY date DESC, id DESC
            """)

        return cursor.fetchall()


def get_bmi_history(name):
    with closing(sqlite3.connect(DB_NAME)) as conn:
        cursor = conn.execute("""
            SELECT date, bmi FROM bmi_records
            WHERE name = ? COLLATE NOCASE
            ORDER BY date ASC, id ASC
        """, (name,))

        return cursor.fetchall()


if __name__ == "__main__":
    create_database()
    print("Database created successfully!")
