"""
Firestore Database Schema for Medical Health Chatbot

Collections and their structure:
"""

FIRESTORE_SCHEMA = {
    "users": {
        "description": "User profiles and authentication data",
        "fields": {
            "uid": "string - Firebase UID (document ID)",
            "email": "string - User email",
            "display_name": "string - User display name",
            "role": "string - enum: user, doctor, admin",
            "permissions": "array - list of permission strings",
            "profile": {
                "age": "number - User age",
                "gender": "string - User gender",
                "blood_type": "string - Blood type (A+, B-, etc)",
                "height_cm": "number - Height in cm",
                "weight_kg": "number - Weight in kg",
                "allergies": "array - List of allergies",
                "chronic_conditions": "array - Chronic health conditions",
                "medications": "array - Current medications with dosages",
                "phone": "string - Phone number"
            },
            "preferences": {
                "language": "string - Preferred language",
                "notifications_enabled": "boolean",
                "email_reminders": "boolean",
                "push_notifications": "boolean",
                "reminder_frequency": "string - daily, weekly, custom"
            },
            "medical_history": {
                "past_surgeries": "array - Previous surgeries with dates",
                "vaccinations": "array - Vaccination records",
                "past_treatments": "array - Previous treatments",
                "family_history": "array - Family medical history"
            },
            "health_metrics": {
                "bmi": "number - Calculated BMI",
                "last_checkup": "timestamp - Last medical checkup",
                "risk_factors": "array - Identified health risk factors"
            },
            "created_at": "timestamp - Account creation date",
            "updated_at": "timestamp - Last profile update",
            "is_active": "boolean - Account active status"
        },
        "indexes": ["email", "role", "created_at"]
    },
    
    "chats": {
        "description": "Chat conversations and messages",
        "fields": {
            "chat_id": "string - Unique chat ID (document ID)",
            "user_id": "string - Reference to user.uid",
            "mode": "string - enum: general, symptom_checker, medicine, first_aid, mental_health",
            "messages": "array - Chat messages",
            "created_at": "timestamp",
            "updated_at": "timestamp",
            "title": "string - Chat title/summary",
            "is_archived": "boolean"
        },
        "subcollections": {
            "messages": {
                "role": "string - 'user' or 'assistant'",
                "content": "string - Message content",
                "feedback": "number - Feedback: 1 (thumbs up), -1 (thumbs down), 0 (none)",
                "timestamp": "timestamp"
            }
        }
    },
    
    "medical_reports": {
        "description": "Uploaded diagnostic reports and analyses",
        "fields": {
            "report_id": "string - Unique report ID (document ID)",
            "user_id": "string - Reference to user.uid",
            "file_name": "string - Original file name",
            "file_url": "string - Storage reference",
            "report_type": "string - enum: blood_test, xray, scan, prescription, etc",
            "extracted_text": "string - OCR extracted text",
            "ai_summary": "string - AI generated summary",
            "key_findings": "array - Key findings from report",
            "created_at": "timestamp",
            "uploaded_at": "timestamp"
        },
        "indexes": ["user_id", "created_at", "report_type"]
    },
    
    "medicines": {
        "description": "Medicine database and information",
        "fields": {
            "medicine_id": "string - Unique medicine ID (document ID)",
            "name": "string - Medicine name",
            "generic_name": "string - Generic/chemical name",
            "category": "string - Drug category",
            "dosage_forms": "array - Available forms (tablet, capsule, injection)",
            "strengths": "array - Available strengths",
            "uses": "array - Medical uses",
            "side_effects": "array - Known side effects",
            "contraindications": "array - When NOT to use",
            "precautions": "array - Important precautions",
            "interactions": "array - Drug interactions",
            "prices": "map - Price by region/pharmacy (simulated)",
            "manufacturer": "string",
            "is_otc": "boolean - Over the counter",
            "requires_prescription": "boolean"
        },
        "indexes": ["name", "category"]
    },
    
    "reminders": {
        "description": "User medication and appointment reminders",
        "fields": {
            "reminder_id": "string - Unique reminder ID (document ID)",
            "user_id": "string - Reference to user.uid",
            "type": "string - enum: medication, appointment, checkup",
            "title": "string - Reminder title",
            "description": "string - Reminder description",
            "scheduled_time": "string - HH:MM format",
            "frequency": "string - enum: once, daily, weekly, custom",
            "days_of_week": "array - Days when reminder triggers (for weekly)",
            "is_active": "boolean",
            "notification_channels": "array - email, push, sms",
            "created_at": "timestamp",
            "next_due": "timestamp"
        },
        "indexes": ["user_id", "is_active", "next_due"]
    },
    
    "health_records": {
        "description": "Structured health records timeline",
        "fields": {
            "record_id": "string - Unique record ID (document ID)",
            "user_id": "string - Reference to user.uid",
            "record_type": "string - enum: symptom, diagnosis, treatment, medication_taken, lab_result",
            "title": "string - Record title",
            "description": "string - Detailed description",
            "related_items": "array - Related report IDs, medicine IDs, etc",
            "severity": "string - mild, moderate, severe (for symptoms/diagnosis)",
            "timestamp": "timestamp",
            "created_at": "timestamp"
        },
        "indexes": ["user_id", "record_type", "timestamp"]
    },
    
    "feedback": {
        "description": "User feedback on chatbot responses",
        "fields": {
            "feedback_id": "string - Unique feedback ID (document ID)",
            "user_id": "string - Reference to user.uid",
            "chat_id": "string - Reference to chat.chat_id",
            "message_id": "string - Reference to specific message",
            "rating": "number - 1 (thumbs up), -1 (thumbs down)",
            "comment": "string - Optional user comment",
            "mode": "string - Chatbot mode used",
            "created_at": "timestamp"
        },
        "indexes": ["user_id", "created_at"]
    },
    
    "admin_analytics": {
        "description": "System-wide analytics and statistics",
        "fields": {
            "analytics_id": "string - Unique ID (document ID)",
            "date": "string - YYYY-MM-DD",
            "total_users": "number - Active users",
            "total_chats": "number - Total chat conversations",
            "average_session_duration": "number - In seconds",
            "mode_usage": "map - Usage count by mode",
            "most_common_symptoms": "array - Top symptoms asked",
            "average_feedback_rating": "number - 0-1 scale",
            "system_errors": "number - Error count",
            "created_at": "timestamp"
        },
        "indexes": ["date"]
    }
}

# Create Firestore indexes (run this during setup)
FIRESTORE_INDEXES = [
    # Users
    {"collection": "users", "fields": [("email", "Ascending")]},
    {"collection": "users", "fields": [("role", "Ascending")]},
    
    # Chats
    {"collection": "chats", "fields": [("user_id", "Ascending"), ("created_at", "Descending")]},
    {"collection": "chats", "fields": [("user_id", "Ascending"), ("mode", "Ascending")]},
    
    # Reports
    {"collection": "medical_reports", "fields": [("user_id", "Ascending"), ("created_at", "Descending")]},
    {"collection": "medical_reports", "fields": [("user_id", "Ascending"), ("report_type", "Ascending")]},
    
    # Reminders
    {"collection": "reminders", "fields": [("user_id", "Ascending"), ("is_active", "Ascending")]},
    {"collection": "reminders", "fields": [("user_id", "Ascending"), ("next_due", "Ascending")]},
    
    # Health Records
    {"collection": "health_records", "fields": [("user_id", "Ascending"), ("timestamp", "Descending")]},
    {"collection": "health_records", "fields": [("user_id", "Ascending"), ("record_type", "Ascending")]},
    
    # Analytics
    {"collection": "admin_analytics", "fields": [("date", "Descending")]}
]
