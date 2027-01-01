"""SQLite user and message storage."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash


@contextmanager
def database(path):
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db(path):
    with database(path) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                room TEXT NOT NULL DEFAULT 'General',
                body TEXT NOT NULL,
                sent_at TEXT NOT NULL
            );
        """)


def register_user(path, username, password):
    try:
        with database(path) as db:
            db.execute(
                "INSERT INTO users(username, password_hash) VALUES (?, ?)",
                (username, generate_password_hash(password))
            )
        return True
    except sqlite3.IntegrityError:
        return False


def authenticate_user(path, username, password):
    with database(path) as db:
        user = db.execute(
            "SELECT username, password_hash FROM users WHERE username = ?",
            (username,)
        ).fetchone()
    if user and check_password_hash(user["password_hash"], password):
        return user["username"]
    return None


def save_message(path, username, body, room="General"):
    sent_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with database(path) as db:
        cursor = db.execute(
            "INSERT INTO messages(username, room, body, sent_at) VALUES (?, ?, ?, ?)",
            (username, room, body, sent_at)
        )
        message_id = cursor.lastrowid
    return dict(id=message_id, username=username, room=room,
                body=body, sent_at=sent_at)


def get_messages(path, room="General"):
    with database(path) as db:
        rows = db.execute(
            """SELECT id, username, room, body, sent_at FROM messages
               WHERE room = ? ORDER BY id DESC LIMIT 100""",
            (room,)
        ).fetchall()
    return [dict(row) for row in reversed(rows)]
