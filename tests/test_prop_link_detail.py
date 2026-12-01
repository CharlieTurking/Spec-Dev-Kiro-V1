from datetime import datetime

from hypothesis import HealthCheck, given, settings, strategies as st

_label = st.text(alphabet="abcdefghijklmnopqrstuvwxyz0123456789", min_size=1, max_size=12)
# The TLD starts with a letter so the host is never parsed as an invalid IPv4 address.
_tld = st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=2, max_size=6)
_host = st.builds(
    lambda labels, tld: ".".join([*labels, tld]),
    st.lists(_label, min_size=0, max_size=2),
    _tld,
)
_urls = st.builds(
    lambda scheme, host, path: f"{scheme}://{host}{path}",
    st.sampled_from(["http", "https"]),
    _host,
    st.text(alphabet="abcXYZ019-._~/", max_size=30).map(lambda p: "/" + p if p else ""),
)

_codes = st.text(
    alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
    min_size=1,
    max_size=20,
)

_SETTINGS = settings(
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)


def _stored_row(conn, code):
    return conn.execute(
        "SELECT short_code, original_url, created_at, click_count "
        "FROM links WHERE short_code = ?",
        (code,),
    ).fetchone()


# Feature: url-shortener, Property 7: Link detail lookup matches stored state, unknown codes 404
# **Validates: Requirements 5.1, 5.2**
@_SETTINGS
@given(url=_urls, clicks=st.integers(min_value=0, max_value=3))
def test_detail_lookup_matches_stored_state(client, conn, url, clicks):
    created = client.post("/api/links", json={"original_url": url})
    assert created.status_code == 201
    code = created.json()["short_code"]

    for _ in range(clicks):
        r = client.get(f"/{code}", follow_redirects=False)
        assert r.status_code == 307

    resp = client.get(f"/api/links/{code}")
    assert resp.status_code == 200
    body = resp.json()

    row = _stored_row(conn, code)
    assert row is not None
    assert body["short_code"] == row["short_code"] == code
    assert body["original_url"] == row["original_url"] == url
    assert body["click_count"] == row["click_count"] == clicks
    assert datetime.fromisoformat(body["created_at"]) == datetime.fromisoformat(
        row["created_at"]
    )


# Feature: url-shortener, Property 7: Link detail lookup matches stored state, unknown codes 404
# **Validates: Requirements 5.1, 5.2**
@_SETTINGS
@given(code=_codes)
def test_detail_lookup_unknown_code_returns_404(client, conn, code):
    # The store is shared across examples, so only test codes that are absent.
    if _stored_row(conn, code) is not None:
        return
    resp = client.get(f"/api/links/{code}")
    assert resp.status_code == 404
    assert isinstance(resp.json()["detail"], str)
