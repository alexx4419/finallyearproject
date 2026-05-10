from datetime import datetime


class ChatMessage:
    def __init__(self, user_message, bot_response, timestamp=None):
        self.user_message = user_message
        self.bot_response = bot_response
        self.timestamp = timestamp or datetime.now().isoformat()

    def to_dict(self):
        return {
            "timestamp": self.timestamp,
            "user": self.user_message,
            "bot": self.bot_response
        }

    @staticmethod
    def from_dict(data):
        return ChatMessage(
            user_message=data.get("user"),
            bot_response=data.get("bot"),
            timestamp=data.get("timestamp")
        )


class ChatSession:
    def __init__(self, user_id):
        self.user_id = user_id
        self.messages = []

    def add_message(self, user_message, bot_response):
        message = ChatMessage(user_message, bot_response)
        self.messages.append(message)

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "messages": [msg.to_dict() for msg in self.messages]
        }

    @staticmethod
    def from_dict(data):
        session = ChatSession(user_id=data.get("user_id"))
        messages = data.get("messages", [])

        for msg in messages:
            session.messages.append(ChatMessage.from_dict(msg))

        return session