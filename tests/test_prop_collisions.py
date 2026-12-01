import string

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from app.deps import get_code_generator
from app.main import app

CODE = st.text(alphabet=string.ascii_letters + string.digits, min_size=6, max_size=6)


# Feature: url-shortener, Property 5: Collision retries succeed until attempts are exhausted
# **Validates: Requirements 3.2, 3.3**
@settings(
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(
    n_collisions=st.integers(min_value=0, max_value=5),
    codes=st.lists(CODE, min_size=6, max_size=6, unique_by=str.lower),
)
def test_collision_retries(client, conn, n_collisions, codes):
    # Independent examples: start from an empty store.
    conn.execute("DELETE FROM links")
    conn.commit()

    colliding, free = codes[:n_collisions], codes[5]
    for code in colliding:
        conn.execute(
            "INSERT INTO links (short_code, original_url, created_at, click_count)"
            " VALUES (?, ?, ?, 0)",
            (code, "https://existing.example/", "2024-01-01T00:00:00+00:00"),
        )
    conn.commit()

    # Script: n collisions, then a free code (or, for 5 collisions, exhaustion
    # happens after exactly 5 attempts so the free code is never reached).
    script = iter(colliding + [free] * 5)
    app.dependency_overrides[get_code_generator] = lambda: (lambda: next(script))
    try:
        resp = client.post("/api/links", json={"original_url": "https://new.example/x"})
    finally:
        app.dependency_overrides.pop(get_code_generator, None)

    rows = {r["short_code"] for r in conn.execute("SELECT short_code FROM links")}
    if n_collisions <= 4:
        assert resp.status_code == 201
        assert resp.json()["short_code"] == free
        assert rows == set(colliding) | {free}
    else:
        assert resp.status_code == 500
        assert rows == set(colliding)
