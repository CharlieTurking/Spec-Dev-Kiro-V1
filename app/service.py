"""Business logic: create links, look them up, count clicks, list links."""
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable

from app.codes import generate_code

_COLUMNS = "short_code, original_url, created_at, click_count"


class CollisionExhaustedError(Exception):
    """Raised when every short code attempt collided with an existing code."""


@dataclass(frozen=True)
class LinkRecord:
    short_code: str
    original_url: str
    created_at: str  # ISO 8601 UTC
    click_count: int
    short_url: str | None = None  # only set by create_link (needs base_url)


def _to_record(row: sqlite3.Row | tuple, short_url: str | None = None) -> LinkRecord:
    return LinkRecord(
        short_code=row[0],
        original_url=row[1],
        created_at=row[2],
        click_count=row[3],
        short_url=short_url,
    )


def create_link(
    conn: sqlite3.Connection,
    original_url: str,
    base_url: str,
    max_attempts: int = 5,
    code_generator: Callable[[], str] = generate_code,
) -> LinkRecord:
    """Insert a link, retrying with a new code on a short code collision."""
    created_at = datetime.now(timezone.utc).isoformat()
    for _ in range(max_attempts):
        code = code_generator()
        try:
            conn.execute(
                "INSERT INTO links (short_code, original_url, created_at, click_count) "
                "VALUES (?, ?, ?, 0)",
                (code, original_url, created_at),
            )
        except sqlite3.IntegrityError:
            continue
        conn.commit()
        return LinkRecord(
            short_code=code,
            original_url=original_url,
            created_at=created_at,
            click_count=0,
            short_url=f"{base_url.rstrip('/')}/{code}",
        )
    raise CollisionExhaustedError(
        f"could not generate a unique short code in {max_attempts} attempts"
    )


def get_link(conn: sqlite3.Connection, short_code: str) -> LinkRecord | None:
    row = conn.execute(
        f"SELECT {_COLUMNS} FROM links WHERE short_code = ?", (short_code,)
    ).fetchone()
    return _to_record(row) if row else None


def record_click(conn: sqlite3.Connection, short_code: str) -> LinkRecord | None:
    """Atomically increment click_count; None if the code does not exist."""
    cur = conn.execute(
        "UPDATE links SET click_count = click_count + 1 WHERE short_code = ?",
        (short_code,),
    )
    if cur.rowcount == 0:
        conn.rollback()
        return None
    conn.commit()
    return get_link(conn, short_code)


def delete_link(conn: sqlite3.Connection, short_code: str) -> bool:
    """Delete a link by short code; return False if it does not exist."""
    cur = conn.execute("DELETE FROM links WHERE short_code = ?", (short_code,))
    conn.commit()
    return cur.rowcount > 0


def list_links(conn: sqlite3.Connection) -> list[LinkRecord]:
    rows = conn.execute(
        f"SELECT {_COLUMNS} FROM links ORDER BY created_at, rowid"
    ).fetchall()
    return [_to_record(r) for r in rows]
