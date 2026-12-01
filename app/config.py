"""Runtime configuration, read from environment variables."""

import os

DB_PATH: str = os.environ.get("DB_PATH", "links.db")
HOST: str = os.environ.get("HOST", "127.0.0.1")
PORT: int = int(os.environ.get("PORT", "8000"))
