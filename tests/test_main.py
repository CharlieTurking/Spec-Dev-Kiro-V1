def test_health_returns_ok_status(client):
    """GET /health returns 200 with {"status": "ok"}."""
    # arrange
    path = "/health"

    # act
    response = client.get(path)

    # assert
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
