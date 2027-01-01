def test_api_root_returns_discovery_information(client):
    response = client.get("/api/v1/")

    assert response.status_code == 200

    data = response.get_json()

    assert data["name"] == "Property Data Studio API"
    assert data["version"] == "1.0.0"
    assert data["api_version"] == "v1"
    assert data["status"] == "running"

    assert "health" in data["endpoints"]
    assert "live" in data["endpoints"]
    assert "ready" in data["endpoints"]
    assert "system" in data["endpoints"]


def test_unknown_endpoint_returns_404(client):
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404


def test_wrong_http_method_returns_405(client):
    response = client.post("/api/v1/health")

    assert response.status_code == 405