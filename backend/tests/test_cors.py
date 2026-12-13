FRONTEND_ORIGIN = "http://localhost:5173"


def test_frontend_origin_is_allowed(client):
    response = client.get("/symptoms/1", headers={"Origin": FRONTEND_ORIGIN})

    assert response.headers["access-control-allow-origin"] == FRONTEND_ORIGIN


def test_unknown_origin_is_not_allowed(client):
    response = client.get("/symptoms/1", headers={"Origin": "http://evil.example"})

    assert "access-control-allow-origin" not in response.headers