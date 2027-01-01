def test_index_returns_success(client):
    response = client.get("/api/v1/")

    assert response.status_code == 200


def test_index_contains_application_information(client):
    response = client.get("/api/v1/")
    data = response.get_json()

    assert data["name"] == "Property Data Studio API"
    assert data["version"] == "1.0.0"
    assert data["api_version"] == "v1"
    assert data["status"] == "running"


def test_index_contains_endpoint_discovery_information(client):
    response = client.get("/api/v1/")
    data = response.get_json()

    assert data["endpoints"] == {
        "health": "/api/v1/health",
        "live": "/api/v1/health/live",
        "ready": "/api/v1/health/ready",
        "system": "/api/v1/system",
    }