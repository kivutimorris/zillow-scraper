def test_health_returns_healthy_status(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "healthy"
    assert data["service"] == "property-data-studio-local-api"
    assert data["version"] == "1.0.0"
    assert data["api_version"] == "v1"


def test_health_live_returns_alive(client):
    response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "alive"
    }


def test_health_ready_returns_ready(client):
    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "ready"
    assert data["service"] == "property-data-studio-local-api"
    assert data["api_version"] == "v1"
    assert data["checks"]["application"]["status"] == "ready"