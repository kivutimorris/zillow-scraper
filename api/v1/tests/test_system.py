def test_system_returns_success(client):
    response = client.get("/api/v1/system")

    assert response.status_code == 200

    data = response.get_json()
    assert data["status"] == "available"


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
    assert isinstance(data["software"]["platform"], str)
    assert isinstance(data["software"]["python_version"], str)


def test_system_contains_hardware_information(client):
    response = client.get("/api/v1/system")
    data = response.get_json()

    assert "hardware" in data

    hardware = data["hardware"]
    cpu = hardware["cpu_cores"]
    memory = hardware["memory"]

    assert isinstance(cpu["logical"], int)
    assert cpu["logical"] > 0

    assert (
        cpu["physical"] is None
        or isinstance(cpu["physical"], int)
    )

    assert isinstance(memory["available"], bool)

    assert (
        memory["total_bytes"] is None
        or isinstance(memory["total_bytes"], int)
    )

    assert (
        memory["available_bytes"] is None
        or isinstance(memory["available_bytes"], int)
    )