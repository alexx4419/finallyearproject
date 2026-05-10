import os
import json
from datetime import datetime


def get_user_log_path(user_id):
    return f"logs/chats/user_{user_id}.json"


def ensure_directory_exists(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)


def read_json_file(filepath):
    if not os.path.exists(filepath):
        return []

    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except:
        return []


def write_json_file(filepath, data):
    ensure_directory_exists(filepath)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)


def append_chat_log(user_id, user_message, bot_response, mode="general", message_id=None):
    filepath = get_user_log_path(user_id)

    data = read_json_file(filepath)

    data.append({
        "timestamp": datetime.now().isoformat(),
        "user": user_message,
        "bot": bot_response,
        "mode": mode,
        "message_id": message_id
    })

    write_json_file(filepath, data)


def get_chat_history(user_id):
    filepath = get_user_log_path(user_id)
    return read_json_file(filepath)

def delete_chat_by_index(user_id, index):
    filepath = get_user_log_path(user_id)

    data = read_json_file(filepath)

    if index < 0 or index >= len(data):
        return False

    # 🔥 remove chat
    data.pop(index)

    write_json_file(filepath, data)
    return True


def clear_all_chats(user_id):
    filepath = get_user_log_path(user_id)
    write_json_file(filepath, [])
    return True