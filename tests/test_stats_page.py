from app.service import create_link


def test_stats_returns_200_html(client):
    """**Validates: Requirements 6.1**"""
    response = client.get("/stats")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


def test_stats_empty_store_shows_no_links_message(client, conn):
    """**Validates: Requirements 6.3**"""
    conn.execute("DELETE FROM links")
    conn.commit()
    response = client.get("/stats")
    assert response.status_code == 200
    assert "No links yet" in response.text


def test_stats_with_link_hides_no_links_message(client, conn):
    """**Validates: Requirements 6.3**"""
    create_link(conn, "http://example.com/a", "http://testserver")
    response = client.get("/stats")
    assert "No links yet" not in response.text
