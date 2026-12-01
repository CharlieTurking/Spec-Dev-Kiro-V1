import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from markupsafe import escape

from app.service import create_link

# Feature: url-shortener, Property 8: Stats page lists all links with escaped URLs

# URL suffixes rich in HTML-special characters.
_suffix = st.lists(
    st.sampled_from(list("<>&\"'/abc123=?#;%-_") + ["<script>", "&amp;", "</td>"]),
    max_size=20,
).map("".join)
_url = _suffix.map(lambda s: "http://example.com/" + s)
_links = st.lists(st.tuples(_url, st.integers(min_value=0, max_value=10**6)), max_size=8)


@settings(
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(links=_links)
def test_stats_page_lists_all_links_with_escaped_urls(client, conn, links):
    """**Validates: Requirements 6.2, 6.4**"""
    conn.execute("DELETE FROM links")
    conn.commit()

    created = []
    for url, clicks in links:
        rec = create_link(conn, url, "http://testserver")
        conn.execute(
            "UPDATE links SET click_count = ? WHERE short_code = ?",
            (clicks, rec.short_code),
        )
        created.append((rec.short_code, url, clicks))
    conn.commit()

    response = client.get("/stats")
    assert response.status_code == 200
    body = response.text

    for code, url, clicks in created:
        assert code in body
        assert f"<td>{clicks}</td>" in body
        assert str(escape(url)) in body

    # No raw tag from stored URLs may appear in the output.
    assert "<script" not in body
