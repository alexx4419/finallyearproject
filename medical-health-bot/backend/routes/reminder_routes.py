from flask import Blueprint, request, jsonify
from utils.reminder_store import add_reminder, get_reminders, delete_reminder

reminder_bp = Blueprint("reminder", __name__)


@reminder_bp.route("/add", methods=["POST"])
def add():
    data = request.json
    user_id = data.get("user_id")

    reminder = {
        "medicine": data.get("medicine"),
        "type": data.get("type"),  # once / daily / weekly
        "time": data.get("time"),
        "day": data.get("day")
    }

    add_reminder(user_id, reminder)
    return jsonify({"message": "Reminder added"})


@reminder_bp.route("/get/<user_id>", methods=["GET"])
def get(user_id):
    return jsonify({"reminders": get_reminders(user_id)})


@reminder_bp.route("/delete", methods=["POST"])
def delete():
    data = request.json
    delete_reminder(data["user_id"], data["index"])
    return jsonify({"message": "Deleted"})