# Design Document

## Overview

The URL Shortener is a single-process Python web service built with FastAPI and served by uvicorn. It exposes a JSON API for creating and reading links, a redirect endpoint for short codes, and an HTML stats page. All state is persisted in a SQLite database file so that data survives restarts. The design favors simplicity: one FastAPI app, one SQLite table, no background workers, no external services.

## Architecture

```
Client
  |
  |  HTTP (POST /api/links, GET /api/links/{code}, GET /{code}, GET /stats)
  v
FastAPI app (uvicorn)
  |-- routers: links.py (API), redirect.py, stats.py
  |-- schemas.py (Pydantic request/response models)
  |-- service.py (business logic: create link, get link, record click, list links)
  |-- codes.py (short code generation)
  |-- db.py (SQLite connection + schema setup)
  v
SQLite file (links.db)
```

Layering:
- **Routers** (FastAPI path operation functions) handle HTTP concerns only: parsing input, calling the service layer, mapping results to HTTP status codes/responses.
- **Service layer** holds the pure business rules: URL validation outcomes, collision retry loop, click counting. It depends on a repository interface backed by SQLite, so it can be unit/property tested against an in-memory SQLite database.
- **Repository / db module** wraps SQLite access (connection setup, schema creation, CRUD statements).
- **Codes module** generates random 6-character codes; injectable so tests can force collisions deterministically.

This separation keeps the demo simple while making the collision-retry logic and validation logic testable without spinning up a real HTTP server.

## Components and Interfaces

### `db.py`
- `get_connection() -> sqlite3.Connection`: opens (and lazily creates) the SQLite file at a configurable path (default `./links.db`), with `check_same_thread=False` and row factory set for dict-like access.
- `init_db(conn)`: creates the `links` table if it does not exist.

Schema:
```sql
CREATE TABLE IF NOT EXISTS links (
    short_code TEXT PRIMARY KEY,
    original_url TEXT NOT NULL,
    created_at TEXT NOT NULL,   -- ISO 8601 UTC timestamp
    click_count INTEGER NOT NULL DEFAULT 0
);
```
The `PRIMARY KEY` constraint on `short_code` is what enforces Short_Code uniqueness (Requirement 3.4) at the storage layer; an `INSERT` that collides raises `sqlite3.IntegrityError`, which the service layer catches to drive the retry loop.

### `codes.py`
- `generate_code(rng: random.Random = random.Random()) -> str`: returns a 6-character string drawn uniformly from `string.ascii_letters + string.digits` (62 symbols). The `rng` parameter is injectable for deterministic tests.

### `schemas.py` (Pydantic models)
- `CreateLinkRequest { original_url: str }` — the field is typed `str` so the raw submitted string is what gets stored and returned. Two validators run in order:
  1. A `@field_validator("original_url", mode="before")` checks `len(raw) <= 2048` on the raw input string, before any Pydantic URL parsing (Requirement 2.4). Non-string input is passed through so the normal type error is raised.
  2. A second validator (default `mode="after"`) validates the string with `TypeAdapter(AnyHttpUrl).validate_python(value)` to reject non-http/https schemes and malformed/hostless URLs (Requirements 2.1, 2.2), then discards the parsed object and **returns the original string unchanged**.

  This avoids URL normalization: `AnyHttpUrl` may rewrite the value (for example adding a trailing `/` to a bare host), so it is used only for validation and never for persistence. The stored and returned `original_url` is exactly the submitted string (Requirements 1.2, 4.1, 5.1). Missing `original_url` is rejected automatically by Pydantic (Requirement 2.3).

```python
class CreateLinkRequest(BaseModel):
    original_url: str

    @field_validator("original_url", mode="before")
    @classmethod
    def check_length(cls, v):
        if isinstance(v, str) and len(v) > 2048:
            raise ValueError("original_url must be at most 2048 characters")
        return v

    @field_validator("original_url")
    @classmethod
    def check_http_url(cls, v: str) -> str:
        TypeAdapter(AnyHttpUrl).validate_python(v)  # validate only
        return v  # persist the raw string as submitted
```
- `LinkResponse { short_code: str, original_url: str, short_url: str, created_at: datetime, click_count: int }`
- `ErrorResponse { detail: str }`

### `service.py`
- `create_link(conn, original_url: str, base_url: str, code_generator: Callable[[], str] = generate_code, max_attempts: int = 5) -> LinkRecord`:
  1. Loop up to `max_attempts` times: call `code_generator()` to get a code, attempt `INSERT` (the raw `original_url` string is stored as-is).
  2. On success, return the new record.
  3. On `IntegrityError` (collision), retry with a new code.
  4. After `max_attempts` collisions, raise `CollisionExhaustedError` (mapped to HTTP 500 by the router).
- `get_link(conn, short_code: str) -> LinkRecord | None`
- `record_click(conn, short_code: str) -> LinkRecord | None`: atomically increments `click_count` for an existing code; returns `None` (no row changed) if the code does not exist, leaving all counts untouched.
- `list_links(conn) -> list[LinkRecord]`: ordered by `created_at`.

### Code generator injection
The code generator is provided to the router through a FastAPI dependency so HTTP-level tests can force collisions:

```python
# app/deps.py
def get_code_generator() -> Callable[[], str]:
    return generate_code  # default: random 6-char codes
```

The `POST /api/links` path operation declares `code_generator: Callable[[], str] = Depends(get_code_generator)` and passes it to `create_link(..., code_generator=code_generator)`. Tests override it with `app.dependency_overrides[get_code_generator] = lambda: forced_generator`, where `forced_generator` returns a scripted sequence of codes (for example the code of an existing link N times, then a free code). Overrides are cleared after each test.

### Routers
- `POST /api/links` → calls `create_link` (with the injected `code_generator`); on success returns 201 with `LinkResponse` (`click_count` is 0 for a fresh link); on `CollisionExhaustedError` returns 500 with `ErrorResponse`; Pydantic validation errors are returned by FastAPI automatically as 422.
- `GET /api/links/{short_code}` → calls `get_link`; 200 with `LinkResponse` or 404 with `ErrorResponse`.
- `GET /{short_code}` → calls `record_click`; if a record is returned, respond 307 with `Location: original_url`; if `None`, respond 404 with `ErrorResponse`.
- `GET /stats` → calls `list_links`; renders an HTML template (Jinja2) listing short code, original URL (auto-escaped by Jinja2), and click count per link, or a "No links yet" message when the list is empty.

### Configuration
- `DB_PATH` (env var, default `links.db`), `HOST` (default `127.0.0.1`), `PORT` (default `8000`). Startup calls `init_db` so first run creates the file and table (Requirement 7.2); subsequent runs reuse existing data (Requirement 7.3).
- `requirements.txt`: `fastapi`, `uvicorn`, `jinja2`, `pydantic`, plus `pytest`, `hypothesis`, and `httpx` for tests (`httpx` is required by FastAPI's `TestClient`).
- Run command: `uvicorn app.main:app --host 127.0.0.1 --port 8000`.

## Data Models

**LinkRecord** (internal representation, mirrors the `links` table row):

| Field | Type | Notes |
|---|---|---|
| short_code | str | exactly 6 chars, `[A-Za-z0-9]`, primary key |
| original_url | str | http/https, ≤ 2048 chars, stored exactly as submitted (no normalization) |
| created_at | str (ISO 8601 UTC) | set at insert time |
| click_count | int | starts at 0, monotonically non-decreasing |

## Error Handling

| Condition | Response |
|---|---|
| Invalid scheme / malformed URL / missing field / URL too long | 422, FastAPI validation error body |
| All 5 code-generation attempts collide | 500, `{"detail": "..."}` |
| Unknown short code on `GET /{code}` | 404, `{"detail": "..."}` |
| Unknown short code on `GET /api/links/{code}` | 404, `{"detail": "..."}` |
| Unexpected DB error | 500, `{"detail": "internal error"}` (FastAPI default exception handler) |

All error paths are side-effect free: no partial writes, no click-count mutation.

## Testing Strategy

- **Unit/example tests**: missing-field request (2.3); URL length boundary at exactly 2048 vs 2049 chars (2.4 edge); all-5-attempts-collide path with a mocked code generator (3.3); `GET /stats` returns 200 HTML (6.1); empty-store stats message (6.3); startup creates DB file and table when absent (7.2).
- **Property tests** (≥100 iterations each, using Hypothesis), run against an in-memory/temp-file SQLite DB and the service layer directly (fast, no network):
  - Properties 1–8 below.
- **HTTP-level tests** use FastAPI's `TestClient` through a pytest fixture. The fixture depends on the app and on the DB dependency (overridden to point at an in-memory or temp-file SQLite database), so it can only be used once `app.main` and `db.py` exist. Service-layer tests do not need it. Collision tests at the HTTP level override `get_code_generator` via `app.dependency_overrides`.
- Integration-flavored property test for restart persistence (7.3) uses a real temp SQLite file (cheap, no network), reopening a fresh connection to simulate a restart.

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Creating a link round-trips through the store

For any valid http/https URL (≤ 2048 characters), creating a link and then immediately fetching it by its returned short code returns a record whose original URL is exactly equal, character for character, to the submitted string (no normalization), whose click count is 0, and whose short URL contains the short code.

**Validates: Requirements 1.1, 1.2, 1.3, 5.1**

### Property 2: Resubmitting a URL creates a distinct link

For any valid URL, submitting it twice produces two links with different short codes, and both links resolve (via lookup) to the same original URL.

**Validates: Requirements 1.4**

### Property 3: Invalid submissions are rejected without side effects

For any input that has a non-http/https scheme, lacks a host, exceeds 2048 characters, or omits the `original_url` field, the creation request is rejected with status 422 and the set of stored links is unchanged.

**Validates: Requirements 2.1, 2.2, 2.3, 2.4**

### Property 4: Short codes are well-formed and unique

For any sequence of created links, every short code is exactly 6 characters drawn only from uppercase letters, lowercase letters, and digits, and no two links in the store ever share the same short code.

**Validates: Requirements 3.1, 3.4**

### Property 5: Collision retries succeed until attempts are exhausted

For any sequence of 0 to 4 forced code collisions followed by a free code, link creation succeeds and the stored short code is the first non-colliding one generated; for 5 forced collisions in a row, creation fails with status 500 and no new link is stored.

**Validates: Requirements 3.2, 3.3**

### Property 6: Redirect resolves and counts clicks, unknown codes do neither

For any created link, issuing N sequential redirect requests to its short code returns status 307 with a Location header equal to its original URL on each request, and leaves its click count equal to N afterward. For any short code not present in the store, a redirect request returns 404 and leaves every existing link's click count unchanged.

**Validates: Requirements 4.1, 4.2, 4.3, 4.4**

### Property 7: Link detail lookup matches stored state, unknown codes 404

For any created link, `GET /api/links/{short_code}` returns status 200 with a body whose short code, original URL, creation timestamp, and click count match the stored record. For any short code not present in the store, the same endpoint returns 404.

**Validates: Requirements 5.1, 5.2**

### Property 8: Stats page lists all links with escaped URLs

For any set of created links with arbitrary click counts, the rendered stats page contains, for every link, its short code, its click count as text, and its original URL rendered as HTML-escaped text (any `<`, `>`, or `&` in the URL appears only in escaped form, never as a raw tag or entity delimiter).

**Validates: Requirements 6.2, 6.4**

### Property 9: Data survives a restart

For any sequence of created links and redirect clicks against a given database file, closing the connection and reopening the database (simulating a process restart) yields the same links with the same original URLs and the same click counts as before the restart.

**Validates: Requirements 7.3**

### Reflection Notes

- Round-trip creation (1.1–1.3) and detail-read (5.1) were merged into Property 1 since reading back the created link is the natural verification that creation persisted correctly before responding.
- Redirect resolution, click counting, and the unknown-code no-op (4.1–4.4) were merged into Property 6 since they share the same setup (a store with/without the target code) and are most efficiently checked together.
- Short-code character-set validity and store-wide uniqueness (3.1, 3.4) were merged into Property 4 since both are observations over the same generated sequence of links.
- Collision retry and collision exhaustion (3.2, 3.3) were merged into Property 5 as two ends of the same parameterized scenario (number of forced collisions: 0–4 succeed, 5 fails).
- List-rendering and HTML-escaping (6.2, 6.4) were merged into Property 8 since escaping is simply an additional assertion on the same rendered output already being checked for content.
- Non-testable/infra items (7.1 DB file existence, 7.4 host/port startup config, 7.5 requirements file presence) and fixed one-off scenarios (2.3 missing field, 3.3 boundary already folded into Property 5, 6.1 stats 200, 6.3 empty message, 7.2 first-run table creation) remain as unit/smoke/example tests rather than properties, per the testing strategy above.
