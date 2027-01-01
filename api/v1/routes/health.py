from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "property-data-studio-local-api",
        "version": "1.0.0",
        "api_version": "v1"
    }), 200


@health_bp.get("/health/live")
def live():
    return jsonify({
        "status": "alive"
    }), 200

@health_bp.get("/health/ready")
def ready():
    return jsonify({
        "status": "ready",
        "service": "property-data-studio-local-api",
        "api_version": "v1",
        "checks": {
            "application": {
                "status": "ready"
            }
        }
    }), 200
