from werkzeug.exceptions import abort


def test_unknown_endpoint_returns_json_404(client):
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    assert response.is_json

    data = response.get_json()

    assert data["error"]["code"] == 404
    assert data["error"]["name"] == "Not Found"
    assert data["error"]["message"] == "Resource not found"


def test_unsupported_method_returns_json_405(client):
    response = client.post("/api/v1/health")

    assert response.status_code == 405
    assert response.is_json

    data = response.get_json()

    assert data["error"]["code"] == 405
    assert data["error"]["name"] == "Method Not Allowed"
    assert data["error"]["message"] == "Method not allowed"


def test_unexpected_exception_returns_json_500(app, client):
    app.config["PROPAGATE_EXCEPTIONS"] = False

    @app.get("/api/v1/test-error")
    def trigger_error():
        raise RuntimeError("Sensitive internal exception details")

    response = client.get("/api/v1/test-error")

    assert response.status_code == 500
    assert response.is_json

    data = response.get_json()

    assert data["error"]["code"] == 500
    assert data["error"]["name"] == "Internal Server Error"
    assert data["error"]["message"] == "An unexpected error occurred"


def test_internal_exception_details_are_not_exposed(app, client):
    app.config["PROPAGATE_EXCEPTIONS"] = False

    @app.get("/api/v1/test-sensitive-error")
    def trigger_sensitive_error():
        raise RuntimeError("database password: secret123")

    response = client.get("/api/v1/test-sensitive-error")

    assert response.status_code == 500
    assert "secret123" not in response.get_data(as_text=True)
    assert "database password" not in response.get_data(as_text=True)


def test_original_http_status_code_is_preserved(app, client):
    @app.get("/api/v1/test-teapot")
    def trigger_teapot():
        abort(418)

    response = client.get("/api/v1/test-teapot")

    assert response.status_code == 418
    assert response.is_json

    data = response.get_json()

    assert data["error"]["code"] == 418
    assert data["error"]["name"] == "I'm a teapot"