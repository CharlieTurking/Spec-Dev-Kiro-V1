import sqlite3

from hypothesis import given, settings, strategies as st

from app.db import init_db
from app.service import create_link, get_link

BASE_URL = "http://localhost:8000"

valid_urls = st.builds(
    lambda scheme, host, path: f"{scheme}://{host}.example.com/{path}",
    st.sampled_from(["http", "https"]),
    st.from_regex(r"[a-z][a-z0-9]{0,20}", fullmatch=True),
    st.from_regex(r"[A-Za-z0-9._~-]{0,50}", fullmatch=True),
)


# Feature: url-shortener, Property 2: Resubmitting a URL creates a distinct link
@settings(max_examples=100, deadline=None)
@given(url=valid_urls)
def test_resubmitting_url_creates_distinct_link(url):
    """**Validates: Requirements 1.4**"""
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        init_db(conn)
        first = create_link(conn, url, BASE_URL)
        second = create_link(conn, url, BASE_URL)

        assert first.short_code != second.short_code
        assert get_link(conn, first.short_code).original_url == url
        assert get_link(conn, second.short_code).original_url == url
    finally:
        conn.close()
