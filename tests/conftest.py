import pytest

from api.v1.app import create_app


@pytest.fixture
def app():
    """
    Create a Flask application configured for testing.
    """

    application = create_app({
        "TESTING": True
    })

    yield application


@pytest.fixture
def client(app):
    """
    Provide a Flask test client.

    Requests are handled in-process.
    No external server or network port is required.
    """

    return app.test_client()
