from flask import Blueprint, request, jsonify
from services.medicine_service import recommend_medicine
from services.price_service import get_price_comparison

medicine_bp = Blueprint('medicine', __name__)


@medicine_bp.route("/recommend", methods=["POST"])
def recommend():
    data = request.json
    condition = data.get("condition")

    if not condition:
        return jsonify({"error": "Condition required"}), 400

    result = recommend_medicine(condition)

    return jsonify(result)


@medicine_bp.route("/price", methods=["POST"])
def price():
    data = request.json
    medicine = data.get("medicine")

    if not medicine:
        return jsonify({"error": "Medicine required"}), 400

    result = get_price_comparison(medicine)

    return jsonify(result)