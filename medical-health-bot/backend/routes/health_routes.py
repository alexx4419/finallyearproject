"""
Health Routes - BMI, Diet Advice, Health Records
"""

from flask import Blueprint, jsonify, request
from services.health_service import get_bmi_calculator, get_diet_advisor, get_health_records

health_bp = Blueprint('health', __name__)


@health_bp.route('/bmi', methods=['POST'])
def calculate_bmi():
    data = request.get_json() or {}
    height = data.get('height_cm')
    weight = data.get('weight_kg')
    if not height or not weight:
        return jsonify({"error": "height_cm and weight_kg are required"}), 400
    try:
        result = get_bmi_calculator().calculate(float(height), float(weight))
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@health_bp.route('/diet', methods=['POST'])
def get_diet():
    data = request.get_json() or {}
    profile = data.get('profile', {})
    try:
        result = get_diet_advisor().get_advice(profile)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@health_bp.route('/records/<user_id>', methods=['GET'])
def get_records(user_id):
    try:
        records = get_health_records().get_records(user_id)
        return jsonify({"records": records, "total": len(records)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@health_bp.route('/records', methods=['POST'])
def add_record():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    record_type = data.get('type', 'general')
    record_data = data.get('data', {})
    if not user_id:
        return jsonify({"error": "user_id required"}), 400
    try:
        result = get_health_records().add_record(user_id, record_type, record_data)
        return jsonify({"status": "success", "record": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@health_bp.route('/records/delete', methods=['POST'])
def delete_record():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    record_id = data.get('record_id')
    if not user_id or record_id is None:
        return jsonify({"error": "user_id and record_id required"}), 400
    try:
        get_health_records().delete_record(user_id, int(record_id))
        return jsonify({"status": "deleted"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
