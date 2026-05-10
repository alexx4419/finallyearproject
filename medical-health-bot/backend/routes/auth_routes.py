from flask import Blueprint, request, jsonify
import firebase_admin
from firebase_admin import auth
from firebase.firebase_admin_init import initialize_firebase
from services.user_service import UserService
from utils.auth_decorators import require_auth, require_role, require_permission

auth_bp = Blueprint('auth', __name__)

# Initialize Firebase once
initialize_firebase()


@auth_bp.route("/verify-token", methods=["POST"])
def verify_token():
    """Verify ID token and get or create user profile"""
    data = request.json
    id_token = data.get("token")

    if not id_token:
        return jsonify({"error": "Token missing"}), 400

    try:
        decoded_token = auth.verify_id_token(id_token)
        uid = decoded_token["uid"]
        email = decoded_token.get("email")
        display_name = decoded_token.get("name")

        # Check if user profile exists
        user_profile = UserService.get_user_profile(uid)
        
        # Create profile if doesn't exist
        if not user_profile:
            user_profile = UserService.create_user_profile(uid, email, display_name)

        return jsonify({
            "message": "Token valid",
            "user": {
                "uid": uid,
                "email": email,
                "display_name": display_name,
                "role": user_profile.get("role"),
                "profile": user_profile.get("profile")
            }
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 401


@auth_bp.route("/profile", methods=["GET"])
def get_profile():
    """Get current user profile"""
    uid = request.headers.get("X-User-ID")
    if not uid:
        return jsonify({"error": "User ID required"}), 401
    
    profile = UserService.get_user_profile(uid)
    if not profile:
        return jsonify({"error": "User profile not found"}), 404
    
    return jsonify(profile), 200


@auth_bp.route("/profile/personalization", methods=["GET"])
def get_personalization_context():
    """Get personalization context for chat (used to tailor responses)"""
    from services.personalization_service import PersonalizationService
    
    uid = request.headers.get("X-User-ID")
    if not uid:
        return jsonify({"error": "User ID required"}), 401
    
    try:
        health_summary = PersonalizationService.get_health_summary(uid)
        safety_warnings = PersonalizationService.get_personalized_safety_warnings(uid)
        recommendations = PersonalizationService.get_personalized_recommendations(uid, "general")
        
        return jsonify({
            "health_summary": health_summary,
            "safety_warnings": safety_warnings,
            "recommendations": recommendations
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@auth_bp.route("/profile", methods=["PUT"])
def update_profile():
    """Update user profile"""
    uid = request.headers.get("X-User-ID")
    if not uid:
        return jsonify({"error": "User ID required"}), 401
    
    data = request.json
    profile = UserService.update_user_profile(uid, data)
    
    if not profile:
        return jsonify({"error": "User not found"}), 404
    
    return jsonify({
        "message": "Profile updated",
        "profile": profile
    }), 200


@auth_bp.route("/profile/health-info", methods=["PUT"])
def update_health_info():
    """Update user health information"""
    uid = request.headers.get("X-User-ID")
    if not uid:
        return jsonify({"error": "User ID required"}), 401
    
    data = request.json
    # Update profile health information
    profile = UserService.update_profile_health_info(uid, data)
    
    if not profile:
        return jsonify({"error": "User not found"}), 404
    
    return jsonify({
        "message": "Health info updated",
        "profile": profile
    }), 200


@auth_bp.route("/profile/medical-history/<history_type>", methods=["POST"])
def add_medical_history(history_type):
    """Add to medical history (surgeries, vaccinations, treatments, family_history)"""
    uid = request.headers.get("X-User-ID")
    if not uid:
        return jsonify({"error": "User ID required"}), 401
    
    if history_type not in ["past_surgeries", "vaccinations", "past_treatments", "family_history"]:
        return jsonify({"error": "Invalid history type"}), 400
    
    data = request.json
    profile = UserService.update_user_medical_history(uid, history_type, data)
    
    if not profile:
        return jsonify({"error": "User not found"}), 404
    
    return jsonify({
        "message": f"Added to {history_type}",
        "profile": profile
    }), 201


@auth_bp.route("/profile/preferences", methods=["PUT"])
def update_preferences():
    """Update user preferences"""
    uid = request.headers.get("X-User-ID")
    if not uid:
        return jsonify({"error": "User ID required"}), 401
    
    data = request.json
    profile = UserService.update_preferences(uid, data)
    
    if not profile:
        return jsonify({"error": "User not found"}), 404
    
    return jsonify({
        "message": "Preferences updated",
        "preferences": profile.get("preferences")
    }), 200


@auth_bp.route("/health-metrics", methods=["PUT"])
def update_health_metrics():
    """Update health metrics (BMI, etc.)"""
    uid = request.headers.get("X-User-ID")
    if not uid:
        return jsonify({"error": "User ID required"}), 401
    
    data = request.json
    weight = data.get("weight_kg")
    height = data.get("height_cm")
    
    profile = UserService.update_health_metrics(uid, weight, height)
    
    if not profile:
        return jsonify({"error": "User not found"}), 404
    
    return jsonify({
        "message": "Health metrics updated",
        "health_metrics": profile.get("health_metrics")
    }), 200


@auth_bp.route("/medications", methods=["POST"])
def add_medication():
    """Add medication to user profile"""
    uid = request.headers.get("X-User-ID")
    if not uid:
        return jsonify({"error": "User ID required"}), 401
    
    data = request.json
    if not data.get("name"):
        return jsonify({"error": "Medication name required"}), 400
    
    profile = UserService.add_medication(uid, data)
    
    if not profile:
        return jsonify({"error": "User not found"}), 404
    
    return jsonify({
        "message": "Medication added",
        "medications": profile.get("profile", {}).get("medications", [])
    }), 201


@auth_bp.route("/medications/<medication_name>", methods=["DELETE"])
def remove_medication(medication_name):
    """Remove medication from user profile"""
    uid = request.headers.get("X-User-ID")
    if not uid:
        return jsonify({"error": "User ID required"}), 401
    
    profile = UserService.remove_medication(uid, medication_name)
    
    if not profile:
        return jsonify({"error": "User not found"}), 404
    
    return jsonify({
        "message": "Medication removed",
        "medications": profile.get("profile", {}).get("medications", [])
    }), 200


# ============ ADMIN ROUTES ============

@auth_bp.route("/admin/users", methods=["GET"])
@require_role("admin")
def get_all_users(uid):
    """Get all users (admin only)"""
    limit = request.args.get("limit", 100, type=int)
    users = UserService.get_all_users(limit)
    
    return jsonify({
        "count": len(users),
        "users": users
    }), 200


@auth_bp.route("/admin/users/search", methods=["GET"])
@require_role("admin")
def search_users(uid):
    """Search users by email or name (admin only)"""
    query = request.args.get("q", "")
    if not query or len(query) < 2:
        return jsonify({"error": "Search query too short"}), 400
    
    users = UserService.search_users(query)
    
    return jsonify({
        "count": len(users),
        "users": users
    }), 200


@auth_bp.route("/admin/users/<user_id>/role", methods=["PUT"])
@require_role("admin")
def set_user_role(user_id, uid):
    """Set user role (admin only)"""
    data = request.json
    role = data.get("role")
    
    if not role:
        return jsonify({"error": "Role required"}), 400
    
    try:
        updated_user = UserService.set_user_role(user_id, role)
        return jsonify({
            "message": f"User role updated to {role}",
            "user": updated_user
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@auth_bp.route("/admin/users/<user_id>/deactivate", methods=["PUT"])
@require_role("admin")
def deactivate_user(user_id, uid):
    """Deactivate user (admin only)"""
    UserService.delete_user_profile(user_id)
    
    return jsonify({
        "message": "User deactivated",
        "user_id": user_id
    }), 200