import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey")

    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

    # Firebase Admin SDK path
    FIREBASE_CREDENTIALS = os.getenv(
        "FIREBASE_CREDENTIALS",
        "firebase/serviceAccountKey.json"
    )

    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads")
    CHAT_LOG_DIR = os.getenv("CHAT_LOG_DIR", "logs/chats")

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    CORS_ORIGINS = ["http://localhost:5173"]

    DEBUG = os.getenv("DEBUG", "True") == "True"