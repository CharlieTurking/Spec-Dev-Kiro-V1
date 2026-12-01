"""Property test for restart persistence."""
import os
import tempfile

from hypothesis import given, settings, strategies as st

from app.db import get_connection, init_db
from app.service import create_link, list_links, record_click

urls = st.builds(
    lambda host, path: f"https://{host}.example.com/{path}",
    st.text(alphabet="abcdefghijklmnopqrstuvwxyz0123456789", min_size=1, max_size=12),
    st.text(alphabet="abcXYZ019-_/?=&", max_size=30),
)


# Feature: url-shortener, Property 9: Data survives a restart
# **Validates: Requirements 7.3**
@settings(max_examples=100, deadline=None)
@given(
    links=st.lists(urls, min_size=0, max_size=8),
    clicks=st.lists(st.integers(min_value=0, max_value=100), min_size=8, max_size=8),
)
def test_data_survives_restart(links, clicks):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "links.db")

        conn = get_connection(path)
        init_db(conn)
        for url in links:
            create_link(conn, url, "http://localhost:8000")
        for rec, n in zip(list_links(conn), clicks):
            for _ in range(n % 5):
                record_click(conn, rec.short_code)
        before = list_links(conn)
        conn.close()

        # Simulate restart: reopen the same file, re-run init_db.
        conn2 = get_connection(path)
        init_db(conn2)
        after = list_links(conn2)
        conn2.close()

        assert len(before) == len(links)
        assert after == before
