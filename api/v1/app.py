from flask import Flask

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