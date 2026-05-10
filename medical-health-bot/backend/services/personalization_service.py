"""
Personalization Service - Tailors AI responses based on user profile data
"""
from typing import Dict, Optional
from services.user_service import UserService


class PersonalizationService:
    """Service for personalizing chatbot responses using user profile data"""
    
    @staticmethod
    def build_context_prompt(uid: str) -> str:
        """
        Build a personalization context prompt based on user profile.
        This context is prepended to chat requests to personalize responses.
        """
        user_profile = UserService.get_user_profile(uid)
        if not user_profile:
            return ""
        
        profile = user_profile.get("profile", {})
        medical_history = user_profile.get("medical_history", {})
        
        context_parts = ["User Profile Context:"]
        
        # Age context
        age = profile.get("age")
        if age:
            age_group = PersonalizationService._get_age_group(age)
            context_parts.append(f"- Age: {age} years ({age_group})")
        
        # Gender context
        gender = profile.get("gender")
        if gender:
            context_parts.append(f"- Gender: {gender}")
        
        # Allergies context
        allergies = profile.get("allergies", [])
        if allergies:
            context_parts.append(f"- Allergies: {', '.join(allergies)}")
        
        # Chronic conditions context
        chronic_conditions = profile.get("chronic_conditions", [])
        if chronic_conditions:
            context_parts.append(f"- Chronic Conditions: {', '.join(chronic_conditions)}")
        
        # Current medications context
        medications = profile.get("medications", [])
        if medications:
            med_names = [m.get("name") for m in medications if isinstance(m, dict)]
            if med_names:
                context_parts.append(f"- Current Medications: {', '.join(med_names)}")
        
        # Medical history context
        if medical_history:
            surgeries = medical_history.get("past_surgeries", [])
            if surgeries:
                surgery_list = [s.get("name") if isinstance(s, dict) else s for s in surgeries]
                context_parts.append(f"- Past Surgeries: {', '.join(surgery_list)}")
            
            family_history = medical_history.get("family_history", [])
            if family_history:
                context_parts.append(f"- Family History: {', '.join([str(f) for f in family_history])}")
        
        return "\n".join(context_parts)
    
    @staticmethod
    def get_personalized_safety_warnings(uid: str) -> Dict:
        """
        Get safety warnings based on user profile.
        Used to flag potential drug interactions, age-specific concerns, etc.
        """
        user_profile = UserService.get_user_profile(uid)
        if not user_profile:
            return {}
        
        profile = user_profile.get("profile", {})
        warnings = {
            "allergies": profile.get("allergies", []),
            "chronic_conditions": profile.get("chronic_conditions", []),
            "age_based": [],
            "pregnancy_related": False
        }
        
        # Age-based warnings
        age = profile.get("age")
        if age:
            if age < 12:
                warnings["age_based"].append("Pediatric patient - ensure age-appropriate dosing")
            elif age > 65:
                warnings["age_based"].append("Senior patient - monitor for drug interactions and side effects")
        
        # Gender-specific
        gender = profile.get("gender")
        if gender and gender.lower() == "female":
            warnings["pregnancy_related"] = True
        
        return warnings
    
    @staticmethod
    def check_medication_interactions(uid: str, medicine_name: str) -> Dict:
        """
        Check if a new medicine might interact with user's current medications.
        Returns potential interactions and warnings.
        """
        user_profile = UserService.get_user_profile(uid)
        if not user_profile:
            return {"interactions": [], "safe": True}
        
        profile = user_profile.get("profile", {})
        medications = profile.get("medications", [])
        
        med_names = []
        for m in medications:
            if isinstance(m, dict):
                med_names.append(m.get("name", "").lower())
            else:
                med_names.append(str(m).lower())
        
        medicine_name_lower = medicine_name.lower()
        
        # Simple interaction database (can be expanded)
        interactions_db = {
            "aspirin": ["ibuprofen", "warfarin", "clopidogrel"],
            "ibuprofen": ["aspirin", "warfarin"],
            "warfarin": ["aspirin", "ibuprofen", "naproxen"],
            "metformin": ["alcohol"],
            "lisinopril": ["potassium", "nsaids"],
        }
        
        interacting_meds = interactions_db.get(medicine_name_lower, [])
        found_interactions = [med for med in interacting_meds if med in med_names]
        
        return {
            "interactions": found_interactions,
            "safe": len(found_interactions) == 0,
            "message": f"⚠️ Potential interaction with: {', '.join(found_interactions)}" if found_interactions else "✅ No known interactions with current medications"
        }
    
    @staticmethod
    def get_health_summary(uid: str) -> Dict:
        """
        Get a summary of user's health profile for quick reference.
        """
        user_profile = UserService.get_user_profile(uid)
        if not user_profile:
            return {}
        
        profile = user_profile.get("profile", {})
        health_metrics = user_profile.get("health_metrics", {})
        medical_history = user_profile.get("medical_history", {})
        
        summary = {
            "age": profile.get("age"),
            "gender": profile.get("gender"),
            "blood_type": profile.get("blood_type"),
            "height_cm": profile.get("height_cm"),
            "weight_kg": profile.get("weight_kg"),
            "bmi": health_metrics.get("bmi"),
            "allergies": profile.get("allergies", []),
            "chronic_conditions": profile.get("chronic_conditions", []),
            "current_medications": len(profile.get("medications", [])),
            "past_surgeries": len(medical_history.get("past_surgeries", [])),
            "vaccinations": len(medical_history.get("vaccinations", []))
        }
        
        return summary
    
    @staticmethod
    def _get_age_group(age: int) -> str:
        """Helper to categorize age into groups."""
        if age < 13:
            return "child"
        elif age < 20:
            return "teen"
        elif age < 60:
            return "adult"
        else:
            return "senior"
    
    @staticmethod
    def get_personalized_recommendations(uid: str, mode: str) -> list:
        """
        Get personalized health recommendations based on user profile.
        """
        user_profile = UserService.get_user_profile(uid)
        if not user_profile:
            return []
        
        profile = user_profile.get("profile", {})
        recommendations = []
        
        # Age-based recommendations
        age = profile.get("age")
        if age and age >= 40:
            recommendations.append("Consider regular health checkups annually (age 40+)")
        if age and age >= 50:
            recommendations.append("Discuss preventive screenings with your doctor")
        
        # BMI-based recommendations
        health_metrics = user_profile.get("health_metrics", {})
        bmi = health_metrics.get("bmi")
        if bmi and bmi > 25:
            recommendations.append("Consider consulting a nutritionist for weight management")
        
        # Chronic condition recommendations
        chronic_conditions = profile.get("chronic_conditions", [])
        if chronic_conditions:
            recommendations.append("Ensure regular medication adherence and doctor follow-ups")
        
        if "diabetes" in [c.lower() for c in chronic_conditions]:
            recommendations.append("Monitor blood sugar levels regularly")
        
        if "hypertension" in [c.lower() for c in chronic_conditions]:
            recommendations.append("Reduce salt intake and monitor blood pressure")
        
        return recommendations
