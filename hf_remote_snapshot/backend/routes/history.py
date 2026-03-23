"""Patient and analysis history routes."""

from flask import Blueprint, jsonify

from backend.routes.auth import api_login_required
from backend.services import storage_service


history_bp = Blueprint("history", __name__, url_prefix="/api")


@history_bp.route("/patients", methods=["GET"])
@api_login_required
def list_patients():
    return jsonify({"patients": storage_service.list_patients()})


@history_bp.route("/patients/<patient_id>", methods=["GET"])
@api_login_required
def get_patient(patient_id):
    patient = storage_service.get_patient(patient_id)
    if patient is None:
        return jsonify({"error": "Patient not found"}), 404
    return jsonify(patient)


@history_bp.route("/analyses", methods=["GET"])
@api_login_required
def list_analyses():
    from flask import request

    patient_id = request.args.get("patient_id")
    return jsonify({"analyses": storage_service.list_analyses(patient_id=patient_id)})
