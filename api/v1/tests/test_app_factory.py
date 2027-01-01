from flask import Flask

from api.v1.app import create_app


def test_create_app_returns_flask_application():
    app = create_app()

    assert isinstance(app, Flask)


def test_create_app_applies_custom_configuration():
    app = create_app({
        "APP_NAME": "Test API",
        "APP_VERSION": "2.0.0",
        "API_VERSION": "v2",
        "TESTING": True,
    })

    assert app.config["APP_NAME"] == "Test API"
    assert app.config["APP_VERSION"] == "2.0.0"
    assert app.config["API_VERSION"] == "v2"
    assert app.config["TESTING"] is True

    response = app.test_client().get("/api/v1/")
    data = response.get_json()

    assert response.status_code == 200
    assert data["name"] == "Test API"
    assert data["version"] == "2.0.0"
    assert data["api_version"] == "v2"