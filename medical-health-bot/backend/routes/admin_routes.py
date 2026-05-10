"""
Admin Routes - User management, analytics, feedback statistics
"""

from flask import Blueprint, jsonify, request
import os
import json
from datetime import datetime

admin_bp = Blueprint('admin', __name__)


def _read_chat_logs():
    """Read all chat log files"""
    users = []
    chat_log_dir = "backend/logs"
    if os.path.exists(chat_log_dir):
        for filename in os.listdir(chat_log_dir):
            if filename.endswith(".json"):
                user_id = filename.replace(".json", "")
                try:
                    with open(os.path.join(chat_log_dir, filename)) as f:
                        data = json.load(f)
                    last_active = "Unknown"
                    if isinstance(data, list) and data:
                        last_active = data[-1].get("timestamp", "Unknown")
                    users.append({
                        "user_id": user_id,
                        "message_count": len(data) if isinstance(data, list) else 0,
                        "last_active": last_active
                    })
                except Exception:
                    users.append({"user_id": user_id, "message_count": 0, "last_active": "Unknown"})
    return users


def _read_feedback():
    """Read feedback data"""
    feedback_file = "backend/feedback_data/feedback.json"
    if os.path.exists(feedback_file):
        with open(feedback_file) as f:
            data = json.load(f)
        return data.get("messages", [])
    return []


@admin_bp.route('/users', methods=['GET'])
def get_users():
    users = _read_chat_logs()
    return jsonify({"users": users, "total": len(users)})


@admin_bp.route('/stats', methods=['GET'])
def get_stats():
    users = _read_chat_logs()
    total_messages = sum(u.get("message_count", 0) for u in users)
    feedback_list = _read_feedback()
    helpful = sum(1 for f in feedback_list if f.get("rating") == 1)
    unhelpful = sum(1 for f in feedback_list if f.get("rating") == -1)
    helpfulness_rate = round((helpful / len(feedback_list) * 100) if feedback_list else 0, 1)
    return jsonify({
        "total_users": len(users),
        "total_messages": total_messages,
        "total_feedback": len(feedback_list),
        "helpful_count": helpful,
        "unhelpful_count": unhelpful,
        "helpfulness_rate": helpfulness_rate
    })


@admin_bp.route('/feedback', methods=['GET'])
def get_all_feedback():
    messages = _read_feedback()
    return jsonify({"feedback": messages[-50:], "total": len(messages)})


@admin_bp.route('/analytics', methods=['GET'])
def get_analytics():
    feedback_list = _read_feedback()
    mode_counts = {}
    mode_ratings = {}
    for item in feedback_list:
        mode = item.get("mode", "general")
        mode_counts[mode] = mode_counts.get(mode, 0) + 1
        if mode not in mode_ratings:
            mode_ratings[mode] = {"helpful": 0, "unhelpful": 0}
        if item.get("rating") == 1:
            mode_ratings[mode]["helpful"] += 1
        elif item.get("rating") == -1:
            mode_ratings[mode]["unhelpful"] += 1

    # Daily message counts from logs
    daily_messages = {}
    chat_log_dir = "backend/logs"
    if os.path.exists(chat_log_dir):
        for filename in os.listdir(chat_log_dir):
            if filename.endswith(".json"):
                try:
                    with open(os.path.join(chat_log_dir, filename)) as f:
                        logs = json.load(f)
                    if isinstance(logs, list):
                        for log in logs:
                            ts = log.get("timestamp", "")
                            date = ts[:10] if ts else datetime.now().strftime("%Y-%m-%d")
                            daily_messages[date] = daily_messages.get(date, 0) + 1
                except Exception:
                    pass

    return jsonify({
        "mode_counts": mode_counts,
        "mode_ratings": mode_ratings,
        "daily_messages": dict(sorted(daily_messages.items())[-7:]),
        "total_feedback": len(feedback_list)
    })
