"""
Chatbot Modes for Medical Health Bot
Implements 5 specialized modes for different medical scenarios
"""

import json
from typing import Dict, List, Any


class BaseMode:
    """Base class for all chatbot modes"""
    
    def __init__(self):
        self.mode_name = "base"
        self.description = "Base mode"
    
    def analyze(self, message: str, user_context: Dict = None) -> Dict[str, Any]:
        """Analyze message and return structured response"""
        raise NotImplementedError


class GeneralMode(BaseMode):
    """General health Q&A mode - basic medical questions"""
    
    def __init__(self):
        self.mode_name = "general"
        self.description = "General health information and Q&A"
    
    def analyze(self, message: str, user_context: Dict = None) -> Dict[str, Any]:
        """Analyze general health questions"""
        return {
            "mode": self.mode_name,
            "type": "general_qa",
            "context": {
                "focus": "general health information",
                "professional_tone": True
            },
            "instructions": "Provide accurate, helpful general medical information. Reference user health data if available.",
            "severity_level": "low"
        }


class SymptomCheckerMode(BaseMode):
    """Symptom analysis mode - analyze symptoms and suggest next steps"""
    
    def __init__(self):
        self.mode_name = "symptom_checker"
        self.description = "Symptom analysis and severity assessment"
        self.severity_levels = {
            "low": "Monitor at home, over-the-counter remedies",
            "moderate": "Consult doctor within 24-48 hours",
            "high": "See doctor immediately",
            "critical": "Seek emergency medical attention"
        }
    
    def _assess_severity(self, message: str) -> str:
        """Assess symptom severity based on keywords"""
        critical_keywords = ["chest pain", "difficulty breathing", "unconscious", "severe bleeding", "poison", "overdose"]
        high_keywords = ["severe", "persistent", "cannot", "emergency", "urgent", "acute"]
        moderate_keywords = ["continues", "worsens", "uncomfortable", "moderate"]
        
        message_lower = message.lower()
        
        for keyword in critical_keywords:
            if keyword in message_lower:
                return "critical"
        
        for keyword in high_keywords:
            if keyword in message_lower:
                return "high"
        
        for keyword in moderate_keywords:
            if keyword in message_lower:
                return "moderate"
        
        return "low"
    
    def analyze(self, message: str, user_context: Dict = None) -> Dict[str, Any]:
        """Analyze symptoms and provide severity assessment"""
        severity = self._assess_severity(message)
        
        return {
            "mode": self.mode_name,
            "type": "symptom_analysis",
            "context": {
                "focus": "symptom analysis with severity assessment",
                "severity": severity,
                "user_medical_history": user_context.get("medical_history") if user_context else None,
                "allergies": user_context.get("allergies") if user_context else None
            },
            "instructions": f"Analyze symptoms and assess severity. SEVERITY: {severity}. {self.severity_levels.get(severity, 'Unknown')}",
            "severity_level": severity,
            "recommendation": self.severity_levels.get(severity, "See doctor for evaluation")
        }


class MedicineMode(BaseMode):
    """Medicine information mode - drug information and interactions"""
    
    def __init__(self):
        self.mode_name = "medicine"
        self.description = "Medicine information, interactions, and dosage"
    
    def analyze(self, message: str, user_context: Dict = None) -> Dict[str, Any]:
        """Analyze medicine-related queries"""
        return {
            "mode": self.mode_name,
            "type": "medicine_lookup",
            "context": {
                "focus": "medicine information and interactions",
                "current_medications": user_context.get("medications") if user_context else None,
                "allergies": user_context.get("allergies") if user_context else None,
                "check_interactions": True
            },
            "instructions": "Provide accurate medicine information. Check for interactions with user's current medications. Include: uses, dosage, side effects, interactions.",
            "severity_level": "medium"
        }


class FirstAidMode(BaseMode):
    """First aid mode - emergency procedures and immediate care"""
    
    def __init__(self):
        self.mode_name = "first_aid"
        self.description = "First aid instructions and emergency procedures"
    
    def analyze(self, message: str, user_context: Dict = None) -> Dict[str, Any]:
        """Analyze first aid situations"""
        return {
            "mode": self.mode_name,
            "type": "first_aid_instructions",
            "context": {
                "focus": "emergency first aid procedures",
                "urgency": "high",
                "step_by_step": True
            },
            "instructions": """Provide clear, step-by-step first aid instructions. Format:
1. IMMEDIATE ACTION: What to do right now
2. PROCEDURE: Step-by-step instructions
3. DO NOT: What to avoid
4. WHEN TO CALL 911: Danger signs to watch for
Always emphasize calling emergency services when appropriate.""",
            "severity_level": "critical"
        }


class MentalHealthMode(BaseMode):
    """Mental health support mode - emotional wellness and mental health guidance"""
    
    def __init__(self):
        self.mode_name = "mental_health"
        self.description = "Mental wellness support and emotional guidance"
    
    def analyze(self, message: str, user_context: Dict = None) -> Dict[str, Any]:
        """Analyze mental health concerns"""
        
        # Detect crisis keywords
        crisis_keywords = ["suicide", "hurt myself", "self harm", "hopeless", "end it"]
        is_crisis = any(keyword in message.lower() for keyword in crisis_keywords)
        
        return {
            "mode": self.mode_name,
            "type": "mental_health_support",
            "context": {
                "focus": "mental wellness and emotional support",
                "crisis_detected": is_crisis,
                "empathetic_tone": True,
                "mental_health_history": user_context.get("mental_health_history") if user_context else None
            },
            "instructions": """Provide empathetic, supportive mental health guidance. Include:
- Validation of feelings
- Practical coping strategies
- Professional resources
- Encouragement to seek professional help if needed
CRISIS PROTOCOL: If crisis detected, provide immediate helpline information.""",
            "crisis_protocol": {
                "enabled": is_crisis,
                "message": "If you're having thoughts of self-harm, please contact emergency services or a crisis helpline immediately.",
                "resources": [
                    "National Suicide Prevention Lifeline: 988",
                    "Crisis Text Line: Text HOME to 741741",
                    "International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/"
                ]
            },
            "severity_level": "critical" if is_crisis else "medium"
        }


class ChatbotModeFactory:
    """Factory for creating chatbot mode instances"""
    
    modes = {
        "general": GeneralMode,
        "symptom_checker": SymptomCheckerMode,
        "medicine": MedicineMode,
        "first_aid": FirstAidMode,
        "mental_health": MentalHealthMode
    }
    
    @classmethod
    def get_mode(cls, mode_name: str) -> BaseMode:
        """Get mode instance by name"""
        mode_class = cls.modes.get(mode_name.lower(), GeneralMode)
        return mode_class()
    
    @classmethod
    def get_all_modes(cls) -> Dict[str, str]:
        """Get all available modes with descriptions"""
        return {
            name: mode_class().description 
            for name, mode_class in cls.modes.items()
        }
    
    @classmethod
    def is_valid_mode(cls, mode_name: str) -> bool:
        """Check if mode is valid"""
        return mode_name.lower() in cls.modes


def get_mode_analysis(mode_name: str, message: str, user_context: Dict = None) -> Dict[str, Any]:
    """Convenience function to get mode analysis"""
    mode = ChatbotModeFactory.get_mode(mode_name)
    return mode.analyze(message, user_context)
