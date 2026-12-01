import sqlite3

from hypothesis import given, settings, strategies as st

from app.db import init_db
from app.schemas import CreateLinkRequest
from app.service import create_link, get_link

BASE_URL = "http://testserver"

_label = st.text(alphabet="abcdefghijklmnopqrstuvwxyz0123456789", min_size=1, max_size=12)
# The TLD starts with a letter so the host is never parsed as an invalid IPv4 address.
_tld = st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=2, max_size=6)
_host = st.builds(
    lambda labels, tld: ".".join([*labels, tld]),
    st.lists(_label, min_size=0, max_size=2),
    _tld,
)
_path_chars = "abcXYZ019-._~/%"
_urls = st.builds(
    lambda scheme, host, port, path, query, frag: (
        f"{scheme}://{host}"
        + (f":{port}" if port is not None else "")
        + path
        + (f"?{query}" if query is not None else "")
        + (f"#{frag}" if frag is not None else "")
    ),
    st.sampled_from(["http", "https"]),
    _host,
    st.none() | st.integers(1, 65535),
    # Empty path is included on purpose: AnyHttpUrl would add a trailing "/".
    st.text(alphabet=_path_chars, max_size=40).map(lambda p: "/" + p if p else ""),
    st.none() | st.text(alphabet="abc=&123", max_size=20),
    st.none() | st.text(alphabet="abc123", max_size=10),
)


# Feature: url-shortener, Property 1: Creating a link round-trips through the store
# **Validates: Requirements 1.1, 1.2, 1.3, 5.1**
@settings(max_examples=100, deadline=None)
@given(url=_urls)
def test_create_then_read_round_trips_exact_url(url):
    # Generated URLs must be accepted by the request schema as submitted.
    assert CreateLinkRequest(original_url=url).original_url == url

    conn = sqlite3.connect(":memory:")
    try:
        init_db(conn)
        created = create_link(conn, url, BASE_URL)
        fetched = get_link(conn, created.short_code)

        assert fetched is not None
        assert created.original_url == url
        assert fetched.original_url == url  # exact, no normalization
        assert fetched.short_code == created.short_code
        assert fetched.click_count == 0
        assert created.short_url is not None
        assert created.short_code in created.short_url
    finally:
        conn.close()
