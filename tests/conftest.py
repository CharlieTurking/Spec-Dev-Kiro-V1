import sqlite3

import pytest


@pytest.fixture
def db_path(tmp_path):
    """Path to a temp-file SQLite database unique to each test."""
    return str(tmp_path / "test_links.db")


@pytest.fixture
def conn(db_path):
    """Temp-file SQLite connection with dict-like rows.

    Schema creation is left to the tests (or to a later fixture) so this
    fixture does not depend on app.db, which is added in task 1.2.
    """
    connection = sqlite3.connect(db_path, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()


@pytest.fixture
def client(conn):
    """TestClient for app.main with get_conn overridden to the temp-file conn.

    The schema is created on the fixture connection. Overrides are cleared
    on teardown.
    """
    from fastapi.testclient import TestClient

    from app.db import get_conn, init_db
    from app.main import app

    init_db(conn)

    def override_get_conn():
        yield conn

    app.dependency_overrides[get_conn] = override_get_conn
    try:
        # Not used as a context manager, so the lifespan (real DB_PATH) is not run.
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
