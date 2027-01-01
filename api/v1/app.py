from flask import Flask
from werkzeug.exceptions import HTTPException

from api.v1.config import APIConfig
from api.v1.routes import register_routes


def create_app(config=None):
    """
    Create and configure the local API application.
    """

    app = Flask(__name__)

    # Load API configuration.
    app.config.from_object(APIConfig)

    # Apply optional configuration overrides.
    if config:
        app.config.update(config)

    # Register API routes.
    register_routes(app)

    # Centralized HTTP error handling.
    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        response = error.get_response()

        error_data = {
            "code": error.code,
            "name": error.name,
            "message": "HTTP request failed",
        }

        if error.code == 400:
            error_data["message"] = "Bad request"
        elif error.code == 401:
            error_data["message"] = "Unauthorized"
        elif error.code == 403:
            error_data["message"] = "Forbidden"
        elif error.code == 404:
            error_data["message"] = "Resource not found"
        elif error.code == 405:
            error_data["message"] = "Method not allowed"
        elif error.code == 415:
            error_data["message"] = "Unsupported media type"

        if hasattr(error, "details"):
            error_data["message"] = error.description
            error_data["details"] = error.details

        response.data = app.json.dumps({
            "error": error_data
        })

        response.content_type = "application/json"

        return response

    # Unexpected application errors.
    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        return {
            "error": {
                "code": 500,
                "name": "Internal Server Error",
                "message": "An unexpected error occurred"
            }
        }, 500

    # API discovery endpoint.
    @app.get("/api/v1/")
    def index():
        return {
            "name": app.config["APP_NAME"],
            "version": app.config["APP_VERSION"],
            "api_version": app.config["API_VERSION"],
            "status": "running",
            "endpoints": {
                "health": "/api/v1/health",
                "live": "/api/v1/health/live",
                "ready": "/api/v1/health/ready",
                "system": "/api/v1/system"
            }
        }, 200

    return app


if __name__ == "__main__":
    application = create_app()

    application.run(
        host=application.config["HOST"],
        port=application.config["PORT"],
        debug=application.config["DEBUG"]
    )