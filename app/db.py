"""SQLite connection and schema setup."""
import sqlite3
from typing import Iterator

from app import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS links (
    short_code TEXT PRIMARY KEY,
    original_url TEXT NOT NULL,
    created_at TEXT NOT NULL,
    click_count INTEGER NOT NULL DEFAULT 0
)
"""


def get_connection(path: str | None = None) -> sqlite3.Connection:
    """Open the SQLite file (created if absent) with dict-like rows.

    Defaults to config.DB_PATH, read at call time.
    """
    conn = sqlite3.connect(path or config.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Create the links table if it does not exist."""
    conn.execute(SCHEMA)
    conn.commit()


def get_conn() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency yielding a connection, closed after the request."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
