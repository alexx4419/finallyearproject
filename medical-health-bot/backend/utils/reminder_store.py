import json
import os

FILE = "reminders.json"


def load_reminders():
    if not os.path.exists(FILE):
        return {}
    with open(FILE, "r") as f:
        return json.load(f)


def save_reminders(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)


def add_reminder(user_id, reminder):
    data = load_reminders()
    data.setdefault(user_id, []).append(reminder)
    save_reminders(data)


def get_reminders(user_id):
    data = load_reminders()
    return data.get(user_id, [])


def delete_reminder(user_id, index):
    data = load_reminders()
    if user_id in data and len(data[user_id]) > index:
        data[user_id].pop(index)
        save_reminders(data)