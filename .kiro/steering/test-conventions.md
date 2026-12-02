---
inclusion: fileMatch
fileMatchPattern: 'tests/**/*.py'
---

# Test conventions

These rules apply only when working with files in `tests/`.

- Name tests `test_<behavior>_<expected_result>`, for example `test_unknown_code_returns_404`.
- Use the shared client and database fixtures from `tests/conftest.py`. Do not create a new `TestClient` in a test.
- Structure each test with `# arrange`, `# act` and `# assert` comments.
- One behavior per test.
