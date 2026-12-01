import os
import sqlite3

import pytest

from app.db import get_connection, init_db


def _insert(conn, code):
    conn.execute(
        "INSERT INTO links (short_code, original_url, created_at) VALUES (?, ?, ?)",
        (code, "http://example.com", "2024-01-01T00:00:00+00:00"),
    )


def test_init_db_creates_file_and_links_table(db_path):
    assert not os.path.exists(db_path)

    conn = get_connection(db_path)
    try:
        init_db(conn)
        assert os.path.exists(db_path)
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='links'"
        ).fetchone()
        assert row is not None
        columns = {r["name"] for r in conn.execute("PRAGMA table_info(links)")}
        assert columns == {"short_code", "original_url", "created_at", "click_count"}
    finally:
        conn.close()


def test_duplicate_short_code_raises_integrity_error(db_path):
    conn = get_connection(db_path)
    try:
        init_db(conn)
        _insert(conn, "abc123")
        conn.commit()
        with pytest.raises(sqlite3.IntegrityError):
            _insert(conn, "abc123")
    finally:
        conn.close()
