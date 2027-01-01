def test_system_returns_success(client):
    response = client.get("/api/v1/system")

    assert response.status_code == 200


def test_system_contains_api_information(client):
    response = client.get("/api/v1/system")
    data = response.get_json()

    assert "api" in data
    assert data["api"]["version"] == "1.0.0"
    assert data["api"]["api_version"] == "v1"
    assert isinstance(data["api"]["uptime_seconds"], int)


def test_system_contains_software_information(client):
    response = client.get("/api/v1/system")
    data = response.get_json()

    assert "software" in data
    assert data["software"]["platform"]
    assert data["software"]["python_version"]


def test_system_contains_hardware_information(client):
    response = client.get("/api/v1/system")
    data = response.get_json()

    assert "hardware" in data
    assert "cpu_cores" in data["hardware"]
    assert "memory" in data["hardware"]

    assert isinstance(
        data["hardware"]["cpu_cores"]["logical"],
        int
    )