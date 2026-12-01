"""Property test for redirects and click counting.

# Feature: url-shortener, Property 6: Redirect resolves and counts clicks, unknown codes do neither
"""
import string

from hypothesis import HealthCheck, assume, given, settings
from hypothesis import strategies as st

_ALNUM = string.ascii_letters + string.digits
_LABEL = st.text(alphabet=string.ascii_lowercase + string.digits, min_size=1, max_size=12)
_PATH = st.text(alphabet=string.ascii_letters + string.digits + "-._~/", max_size=40)

urls = st.builds(
    lambda scheme, host, tld, path: f"{scheme}://{host}.{tld}/{path}",
    st.sampled_from(["http", "https"]),
    _LABEL,
    st.sampled_from(["com", "org", "io"]),
    _PATH,
)
codes = st.text(alphabet=_ALNUM, min_size=6, max_size=6)

_SETTINGS = settings(
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)


def _create(client, url):
    resp = client.post("/api/links", json={"original_url": url})
    assert resp.status_code == 201
    return resp.json()["short_code"]


def _clicks(client, code):
    resp = client.get(f"/api/links/{code}")
    assert resp.status_code == 200
    return resp.json()["click_count"]


@_SETTINGS
@given(url=urls, n=st.integers(min_value=0, max_value=5))
def test_redirect_resolves_and_counts_clicks(client, url, n):
    """**Validates: Requirements 4.1, 4.2**"""
    code = _create(client, url)  # new link per example; client is reused
    before = _clicks(client, code)
    assert before == 0

    for _ in range(n):
        resp = client.get(f"/{code}", follow_redirects=False)
        assert resp.status_code == 307
        assert resp.headers["location"] == url

    assert _clicks(client, code) == before + n


@_SETTINGS
@given(existing=st.lists(urls, min_size=0, max_size=3), unknown=codes)
def test_unknown_code_404_and_counts_unchanged(client, conn, existing, unknown):
    """**Validates: Requirements 4.3, 4.4**"""
    created = [_create(client, u) for u in existing]
    # Click existing links a bit so counts are non-trivial.
    for c in created:
        client.get(f"/{c}", follow_redirects=False)
    # The shared client accumulates links across examples; the unknown code
    # must be absent from the whole store, not just this example's links.
    assume(client.get(f"/api/links/{unknown}").status_code == 404)

    def snapshot():
        rows = conn.execute("SELECT short_code, click_count FROM links").fetchall()
        return {r["short_code"]: r["click_count"] for r in rows}

    before = snapshot()

    resp = client.get(f"/{unknown}", follow_redirects=False)
    assert resp.status_code == 404
    assert isinstance(resp.json()["detail"], str)

    assert snapshot() == before
