import firebase_admin
from firebase_admin import firestore, auth as firebase_auth
from datetime import datetime
from typing import Dict, Optional, List
from firebase.firebase_admin_init import initialize_firebase

initialize_firebase()
db = firestore.client()

class UserService:
    """Service for managing user profiles and RBAC"""
    
    # User roles
    ROLES = {
        "user": "user",
        "doctor": "doctor",
        "admin": "admin"
    }
    
    # Permissions mapping
    PERMISSIONS = {
        "user": ["view_chat", "view_own_reports", "view_own_health"],
        "doctor": ["view_chat", "view_own_reports", "view_own_health", "view_patient_profiles"],
        "admin": ["view_chat", "view_own_reports", "view_own_health", "view_all_users", "manage_users", "manage_content", "view_analytics"]
    }

    @staticmethod
    def create_user_profile(uid: str, email: str, display_name: str = None) -> Dict:
        """Create a new user profile with default values"""
        user_data = {
            "uid": uid,
            "email": email,
            "display_name": display_name or email.split("@")[0],
            "role": "user",  # Default role
            "permissions": UserService.PERMISSIONS["user"],
            "profile": {
                "age": None,
                "gender": None,
                "blood_type": None,
                "height_cm": None,
                "weight_kg": None,
                "allergies": [],
                "chronic_conditions": [],
                "medications": [],
                "phone": None
            },
            "preferences": {
                "language": "en",
                "notifications_enabled": True,
                "email_reminders": True,
                "push_notifications": True,
                "reminder_frequency": "daily"
            },
            "medical_history": {
                "past_surgeries": [],
                "vaccinations": [],
                "past_treatments": [],
                "family_history": []
            },
            "health_metrics": {
                "bmi": None,
                "last_checkup": None,
                "risk_factors": []
            },
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "is_active": True
        }
        
        db.collection("users").document(uid).set(user_data)
        return user_data

    @staticmethod
    def get_user_profile(uid: str) -> Optional[Dict]:
        """Get user profile by UID"""
        doc = db.collection("users").document(uid).get()
        if doc.exists:
            return doc.to_dict()
        return None

    @staticmethod
    def update_user_profile(uid: str, updates: Dict) -> Dict:
        """Update user profile fields"""
        update_data = {**updates, "updated_at": datetime.now()}
        db.collection("users").document(uid).update(update_data)
        return UserService.get_user_profile(uid)

    @staticmethod
    def update_profile_health_info(uid: str, health_info: Dict) -> Dict:
        """Update health information (age, blood type, allergies, etc.)"""
        profile_updates = {f"profile.{key}": value for key, value in health_info.items()}
        profile_updates["updated_at"] = datetime.now()
        db.collection("users").document(uid).update(profile_updates)
        return UserService.get_user_profile(uid)

    @staticmethod
    def update_user_medical_history(uid: str, history_type: str, data: Dict) -> Dict:
        """Add to medical history (surgeries, vaccinations, treatments, family history)"""
        user = UserService.get_user_profile(uid)
        if not user:
            return None
        
        history = user.get("medical_history", {})
        
        if history_type in history and isinstance(history[history_type], list):
            history[history_type].append({
                **data,
                "recorded_at": datetime.now().isoformat()
            })
        
        db.collection("users").document(uid).update({
            "medical_history": history,
            "updated_at": datetime.now()
        })
        return UserService.get_user_profile(uid)

    @staticmethod
    def set_user_role(uid: str, role: str) -> Optional[Dict]:
        """Set user role (admin function)"""
        if role not in UserService.ROLES.values():
            raise ValueError(f"Invalid role: {role}")
        
        permissions = UserService.PERMISSIONS.get(role, [])
        db.collection("users").document(uid).update({
            "role": role,
            "permissions": permissions,
            "updated_at": datetime.now()
        })
        return UserService.get_user_profile(uid)

    @staticmethod
    def get_user_role(uid: str) -> Optional[str]:
        """Get user role"""
        user = UserService.get_user_profile(uid)
        return user.get("role") if user else None

    @staticmethod
    def has_permission(uid: str, permission: str) -> bool:
        """Check if user has specific permission"""
        user = UserService.get_user_profile(uid)
        if not user:
            return False
        return permission in user.get("permissions", [])

    @staticmethod
    def get_user_permissions(uid: str) -> List[str]:
        """Get all user permissions"""
        user = UserService.get_user_profile(uid)
        return user.get("permissions", []) if user else []

    @staticmethod
    def get_all_users(limit: int = 100) -> List[Dict]:
        """Get all users (admin function)"""
        docs = db.collection("users").limit(limit).stream()
        return [doc.to_dict() for doc in docs]

    @staticmethod
    def search_users(search_query: str, limit: int = 20) -> List[Dict]:
        """Search users by email or display name"""
        docs = db.collection("users").limit(limit).stream()
        results = []
        query_lower = search_query.lower()
        
        for doc in docs:
            user = doc.to_dict()
            if (query_lower in user.get("email", "").lower() or
                query_lower in user.get("display_name", "").lower()):
                results.append(user)
        
        return results

    @staticmethod
    def delete_user_profile(uid: str) -> bool:
        """Soft delete user profile (mark as inactive)"""
        db.collection("users").document(uid).update({
            "is_active": False,
            "updated_at": datetime.now()
        })
        return True

    @staticmethod
    def calculate_bmi(weight_kg: float, height_cm: float) -> float:
        """Calculate BMI from weight and height"""
        height_m = height_cm / 100
        bmi = weight_kg / (height_m ** 2)
        return round(bmi, 2)

    @staticmethod
    def update_health_metrics(uid: str, weight_kg: float = None, height_cm: float = None) -> Dict:
        """Update health metrics like BMI"""
        user = UserService.get_user_profile(uid)
        if not user:
            return None
        
        profile = user.get("profile", {})
        if weight_kg:
            profile["weight_kg"] = weight_kg
        if height_cm:
            profile["height_cm"] = height_cm
        
        metrics = user.get("health_metrics", {})
        if profile.get("weight_kg") and profile.get("height_cm"):
            metrics["bmi"] = UserService.calculate_bmi(
                profile["weight_kg"],
                profile["height_cm"]
            )
        
        db.collection("users").document(uid).update({
            "profile": profile,
            "health_metrics": metrics,
            "updated_at": datetime.now()
        })
        return UserService.get_user_profile(uid)

    @staticmethod
    def add_medication(uid: str, medication: Dict) -> Dict:
        """Add medication to user's current medications"""
        user = UserService.get_user_profile(uid)
        if not user:
            return None
        
        profile = user.get("profile", {})
        medications = profile.get("medications", [])
        medications.append({
            **medication,
            "added_at": datetime.now().isoformat()
        })
        
        profile["medications"] = medications
        db.collection("users").document(uid).update({
            "profile": profile,
            "updated_at": datetime.now()
        })
        return UserService.get_user_profile(uid)

    @staticmethod
    def remove_medication(uid: str, medication_name: str) -> Dict:
        """Remove medication from user's current medications"""
        user = UserService.get_user_profile(uid)
        if not user:
            return None
        
        profile = user.get("profile", {})
        medications = profile.get("medications", [])
        medications = [m for m in medications if m.get("name") != medication_name]
        
        profile["medications"] = medications
        db.collection("users").document(uid).update({
            "profile": profile,
            "updated_at": datetime.now()
        })
        return UserService.get_user_profile(uid)

    @staticmethod
    def update_preferences(uid: str, preferences: Dict) -> Dict:
        """Update user preferences"""
        user = UserService.get_user_profile(uid)
        if not user:
            return None
        
        current_prefs = user.get("preferences", {})
        updated_prefs = {**current_prefs, **preferences}
        
        db.collection("users").document(uid).update({
            "preferences": updated_prefs,
            "updated_at": datetime.now()
        })
        return UserService.get_user_profile(uid)
