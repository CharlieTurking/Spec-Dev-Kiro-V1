"""Property 3: Invalid submissions are rejected without side effects."""
import string

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from app import service

SETTINGS = settings(
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

_label = st.text(alphabet=string.ascii_lowercase + string.digits, min_size=1, max_size=12)
_path = st.text(alphabet=string.ascii_letters + string.digits + "/-_", max_size=30)

# Non-http(s) schemes with an otherwise well-formed authority.
bad_scheme_urls = st.builds(
    lambda scheme, host, path: f"{scheme}://{host}.com/{path}",
    st.sampled_from(["ftp", "file", "ws", "wss", "ssh", "gopher", "ldap", "data"]),
    _label,
    _path,
)

# Hostless / malformed: http(s) with empty host, or text with no scheme at all.
hostless_urls = st.one_of(
    st.sampled_from(["http://", "https://", "http://:80", "https://:8080/x", ""]),
    st.text(alphabet=string.ascii_letters + string.digits + " ./-_", max_size=40),
    _label.map(lambda h: f"{h}.com/path"),
)

# Over 2048 characters, otherwise a valid-looking http(s) URL.
too_long_urls = st.builds(
    lambda scheme, host, extra: f"{scheme}://{host}.com/" + "a" * (2049 - len(f"{scheme}://{host}.com/") + extra),
    st.sampled_from(["http", "https"]),
    _label,
    st.integers(min_value=0, max_value=500),
)

invalid_urls = st.one_of(bad_scheme_urls, hostless_urls, too_long_urls)

# Missing field: body without original_url.
missing_field_bodies = st.dictionaries(
    st.text(alphabet=string.ascii_lowercase + "_", min_size=1, max_size=10).filter(
        lambda k: k != "original_url"
    ),
    st.one_of(st.text(max_size=20), st.integers(), st.none()),
    max_size=3,
)


def _count(conn):
    return len(service.list_links(conn))


# Feature: url-shortener, Property 3: Invalid submissions are rejected without side effects
# **Validates: Requirements 2.1, 2.2, 2.4**
@SETTINGS
@given(url=invalid_urls)
def test_invalid_url_rejected_without_side_effects(client, conn, url):
    before = _count(conn)
    resp = client.post("/api/links", json={"original_url": url})
    assert resp.status_code == 422
    assert _count(conn) == before


# Feature: url-shortener, Property 3: Invalid submissions are rejected without side effects
# **Validates: Requirements 2.3**
@SETTINGS
@given(body=missing_field_bodies)
def test_missing_field_rejected_without_side_effects(client, conn, body):
    before = _count(conn)
    resp = client.post("/api/links", json=body)
    assert resp.status_code == 422
    assert _count(conn) == before
