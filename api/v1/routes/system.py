from flask import Blueprint, jsonify

from api.v1.services.system_service import get_system_info


system_bp = Blueprint("system", __name__)


@system_bp.get("/system")
def system():
    return jsonify(get_system_info()), 200
