from api.v1.routes.health import health_bp
from api.v1.routes.system import system_bp


def register_routes(app):
    """
    Register all API v1 route blueprints.
    """

    app.register_blueprint(
        health_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        system_bp,
        url_prefix="/api/v1"
    )
