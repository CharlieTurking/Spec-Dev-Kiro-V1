# Implementation Plan: URL Shortener

## Overview

Implement the FastAPI URL shortener in Python, bottom-up: project setup, SQLite layer, code generation and schemas, service layer, routers, then app wiring. Tests use pytest, Hypothesis, and FastAPI's `TestClient` against a temp-file SQLite database. The service layer is built before the routers so the business rules are testable without HTTP.

## Tasks

- [ ] 1. Set up project structure and database layer
  - [ ] 1.1 Create project scaffolding and configuration
    - Create `app/__init__.py`, `app/config.py` (reads `DB_PATH` default `links.db`, `HOST` default `127.0.0.1`, `PORT` default `8000`), and `tests/__init__.py`
    - Create `requirements.txt` with `fastapi`, `uvicorn`, `jinja2`, `pydantic`, plus `pytest`, `hypothesis`, `httpx` for tests
    - Add `tests/conftest.py` with a fixture providing a temp-file SQLite connection (the `TestClient` fixture is added in 5.4, once the app and DB dependency exist)
    - _Requirements: 7.4, 7.5_

  - [ ] 1.2 Implement `app/db.py`
    - `get_connection()` opening the file at `DB_PATH` with `check_same_thread=False` and a dict-like row factory
    - `init_db(conn)` creating the `links` table with `short_code TEXT PRIMARY KEY`, `original_url`, `created_at`, `click_count INTEGER NOT NULL DEFAULT 0`
    - A `get_conn` FastAPI dependency that yields a connection
    - _Requirements: 3.4, 7.1, 7.2_

  - [ ]* 1.3 Write unit tests for database setup
    - Starting with no database file creates the file and the `links` table
    - Inserting a duplicate `short_code` raises `sqlite3.IntegrityError`
    - _Requirements: 3.4, 7.2_

- [ ] 2. Implement short code generation and schemas
  - [ ] 2.1 Implement `app/codes.py`
    - `generate_code(rng=random.Random())` returns 6 characters drawn from `string.ascii_letters + string.digits`
    - _Requirements: 3.1_

  - [ ] 2.2 Implement `app/schemas.py`
    - `CreateLinkRequest` with `original_url: str`
    - A `mode="before"` validator enforcing the 2048-character limit on the raw string
    - An after-validator that checks the value with `AnyHttpUrl` (rejecting non-http(s) schemes and hostless URLs) but returns the raw string unchanged, with no normalization
    - `LinkResponse` (`short_code`, `original_url`, `short_url`, `created_at`, `click_count`) and `ErrorResponse` (`detail`)
    - _Requirements: 2.1, 2.2, 2.3, 2.4_

  - [ ]* 2.3 Write unit tests for schemas
    - Missing `original_url` is rejected
    - A URL of exactly 2048 characters is accepted and 2049 characters is rejected
    - `ftp://` scheme and hostless URLs are rejected
    - A valid URL that `AnyHttpUrl` would normalize (e.g. `http://example.com`, which gains a trailing slash) is returned unchanged
    - _Requirements: 2.1, 2.2, 2.3, 2.4_

- [ ] 3. Implement the service layer
  - [ ] 3.1 Implement `app/service.py`
    - Define `LinkRecord` and `CollisionExhaustedError`
    - `create_link(conn, original_url, base_url, max_attempts=5, code_generator=generate_code)`: retry on `IntegrityError`, commit on success, raise `CollisionExhaustedError` after 5 collisions with nothing stored
    - `get_link`, `record_click` (single atomic `UPDATE ... SET click_count = click_count + 1`, returns `None` when no row changed), and `list_links` ordered by `created_at`
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 3.2, 3.3, 4.2, 4.4, 5.1_

  - [ ]* 3.2 Write property test for create/read round trip
    - **Property 1: Creating a link round-trips through the store**
    - Assert the stored `original_url` equals the submitted string exactly (no normalization)
    - **Validates: Requirements 1.1, 1.2, 1.3, 5.1**

  - [ ]* 3.3 Write property test for resubmitted URLs
    - **Property 2: Resubmitting a URL creates a distinct link**
    - **Validates: Requirements 1.4**

  - [ ]* 3.4 Write property test for short code format and uniqueness
    - **Property 4: Short codes are well-formed and unique**
    - **Validates: Requirements 3.1, 3.4**

  - [ ]* 3.5 Write property test for restart persistence
    - **Property 9: Data survives a restart**
    - Use a temp SQLite file; close and reopen the connection between create/click and verification
    - **Validates: Requirements 7.3**

- [ ] 4. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 5. Implement routers and wire the application
  - [ ] 5.1 Implement `app/routers/links.py`
    - `POST /api/links` returns 201 with `LinkResponse`, and 500 with `ErrorResponse` on `CollisionExhaustedError`
    - `GET /api/links/{short_code}` returns 200 with `LinkResponse` or 404 with `ErrorResponse`
    - Build `short_url` from the request base URL
    - Add `app/deps.py` with a `get_code_generator` FastAPI dependency returning `generate_code` by default
    - The `POST /api/links` handler takes `code_generator = Depends(get_code_generator)` and passes it to `create_link` as `code_generator`
    - _Requirements: 1.1, 1.2, 3.2, 3.3, 5.1, 5.2_

  - [ ] 5.2 Implement `app/routers/redirect.py`
    - `GET /{short_code}` calls `record_click`; returns 307 with `Location` set to the original URL, or 404 with `ErrorResponse` for an unknown code
    - _Requirements: 4.1, 4.2, 4.3, 4.4_

  - [ ] 5.3 Implement `app/routers/stats.py` and `app/templates/stats.html`
    - `GET /stats` renders a Jinja2 template listing short code, original URL, and click count for each link, with autoescaping enabled
    - Show a "No links yet" message when there are no links
    - _Requirements: 6.1, 6.2, 6.3, 6.4_

  - [ ] 5.4 Implement `app/main.py` and wire everything together
    - Create the FastAPI app, call `init_db` on startup, and include the routers
    - Include the links and stats routers before the redirect router so `/stats` and `/api/...` are not captured by `/{short_code}`
    - Confirm the run command `uvicorn app.main:app --host 127.0.0.1 --port 8000` works
    - Add a `TestClient` fixture to `tests/conftest.py` that builds the app from `app.main`, overrides the `get_conn` dependency with the temp-file connection, and clears `app.dependency_overrides` on teardown
    - _Requirements: 7.1, 7.2, 7.3, 7.4_

  - [ ]* 5.5 Write property test for invalid submissions
    - **Property 3: Invalid submissions are rejected without side effects**
    - Use `TestClient` and assert 422 plus an unchanged link count
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.4**

  - [ ]* 5.6 Write property test for collision retries
    - **Property 5: Collision retries succeed until attempts are exhausted**
    - Override `get_code_generator` via `app.dependency_overrides` with a forced code generator; 0 to 4 collisions succeed, 5 collisions return 500 and store nothing
    - **Validates: Requirements 3.2, 3.3**

  - [ ]* 5.7 Write property test for redirects and click counting
    - **Property 6: Redirect resolves and counts clicks, unknown codes do neither**
    - Use `follow_redirects=False` and assert 307, the `Location` header, and the final click count
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4**

  - [ ]* 5.8 Write property test for link detail lookup
    - **Property 7: Link detail lookup matches stored state, unknown codes 404**
    - **Validates: Requirements 5.1, 5.2**

  - [ ]* 5.9 Write property test for the stats page
    - **Property 8: Stats page lists all links with escaped URLs**
    - **Validates: Requirements 6.2, 6.4**

  - [ ]* 5.10 Write unit tests for the stats page
    - `GET /stats` returns 200 with an HTML content type
    - An empty store shows the "no links" message
    - _Requirements: 6.1, 6.3_

- [ ] 6. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP
- Each task references specific requirements for traceability
- Property tests use Hypothesis with at least 100 iterations each
- Requirement 7.4 (default host and port) is met by the run command and `config.py` defaults; Requirement 7.5 by `requirements.txt`

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["1.2", "2.1", "2.2"] },
    { "id": 2, "tasks": ["1.3", "2.3", "3.1"] },
    { "id": 3, "tasks": ["3.2", "3.3", "3.4", "3.5", "5.1", "5.2", "5.3"] },
    { "id": 4, "tasks": ["5.4"] },
    { "id": 5, "tasks": ["5.5", "5.6", "5.7", "5.8", "5.9", "5.10"] }
  ]
}
```
