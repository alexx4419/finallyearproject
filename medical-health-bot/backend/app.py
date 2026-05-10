from flask import Flask, jsonify
from flask_cors import CORS
import os

from config import Config
from routes.auth_routes import auth_bp
from routes.chat_routes import chat_bp
from routes.location_routes import location_bp
from routes.medicine_routes import medicine_bp
from routes.report_routes import report_bp
from routes.reminder_routes import reminder_bp
from routes.admin_routes import admin_bp
from routes.health_routes import health_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure folders exist
    os.makedirs(app.config.get("UPLOAD_FOLDER", "backend/uploads"), exist_ok=True)
    os.makedirs(app.config.get("CHAT_LOG_DIR", "backend/logs"), exist_ok=True)
    os.makedirs("backend/health_records", exist_ok=True)
    os.makedirs("backend/feedback_data", exist_ok=True)

    CORS(app, origins=app.config.get("CORS_ORIGINS", ["http://localhost:5173", "http://localhost:3000"]))

    # Register Blueprints
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(chat_bp, url_prefix="/api/chat")
    app.register_blueprint(location_bp, url_prefix="/api/location")
    app.register_blueprint(medicine_bp, url_prefix="/api/medicine")
    app.register_blueprint(report_bp, url_prefix="/api/report")
    app.register_blueprint(reminder_bp, url_prefix="/api/reminder")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(health_bp, url_prefix="/api/health")

    @app.route("/")
    def home():
        return jsonify({
            "message": "Medical Health Bot API is running 🚀",
            "version": "2.0",
            "endpoints": [
                "/api/auth", "/api/chat", "/api/medicine", "/api/report",
                "/api/reminder", "/api/location", "/api/health", "/api/admin"
            ]
        })

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Route not found"}), 404

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({"error": "Internal server error"}), 500

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)