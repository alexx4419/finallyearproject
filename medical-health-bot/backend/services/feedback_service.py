"""
Feedback Service
Manages feedback collection and analysis for chatbot responses
"""

import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import statistics


class FeedbackStore:
    """Local storage for feedback data"""
    
    def __init__(self, storage_dir: str = "backend/feedback_data"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        self.feedback_file = os.path.join(storage_dir, "feedback.json")
        self.load_feedback()
    
    def load_feedback(self):
        """Load feedback from file"""
        if os.path.exists(self.feedback_file):
            with open(self.feedback_file, 'r') as f:
                self.feedback_data = json.load(f)
        else:
            self.feedback_data = {
                "messages": [],
                "stats": {}
            }
    
    def save_feedback(self):
        """Save feedback to file"""
        os.makedirs(self.storage_dir, exist_ok=True)
        with open(self.feedback_file, 'w') as f:
            json.dump(self.feedback_data, f, indent=2)
    
    def add_feedback(self, feedback: Dict) -> Dict:
        """Add feedback entry"""
        feedback["timestamp"] = datetime.now().isoformat()
        feedback["id"] = len(self.feedback_data["messages"])
        self.feedback_data["messages"].append(feedback)
        self.save_feedback()
        return feedback
    
    def get_feedback(self, feedback_id: int) -> Optional[Dict]:
        """Get feedback by ID"""
        for msg in self.feedback_data["messages"]:
            if msg.get("id") == feedback_id:
                return msg
        return None
    
    def get_all_feedback(self) -> List[Dict]:
        """Get all feedback"""
        return self.feedback_data["messages"]
    
    def get_user_feedback(self, user_id: str) -> List[Dict]:
        """Get feedback from specific user"""
        return [msg for msg in self.feedback_data["messages"] if msg.get("user_id") == user_id]
    
    def get_mode_feedback(self, mode: str) -> List[Dict]:
        """Get feedback for specific mode"""
        return [msg for msg in self.feedback_data["messages"] if msg.get("mode") == mode]


class FeedbackService:
    """Service for managing and analyzing feedback"""
    
    def __init__(self, storage_dir: str = "backend/feedback_data"):
        self.store = FeedbackStore(storage_dir)
    
    def submit_feedback(self, message_id: str, user_id: str, rating: int, 
                       mode: str, content: str = "", additional_comments: str = "") -> Dict:
        """Submit feedback for a message"""
        
        if rating not in [-1, 0, 1]:
            return {"error": "Rating must be -1, 0, or 1"}
        
        feedback = {
            "message_id": message_id,
            "user_id": user_id,
            "rating": rating,
            "rating_label": self._rating_to_label(rating),
            "mode": mode,
            "content": content,
            "additional_comments": additional_comments,
            "timestamp": datetime.now().isoformat()
        }
        
        result = self.store.add_feedback(feedback)
        return result
    
    def _rating_to_label(self, rating: int) -> str:
        """Convert rating to label"""
        if rating == 1:
            return "helpful"
        elif rating == -1:
            return "unhelpful"
        else:
            return "neutral"
    
    def get_mode_stats(self, mode: str) -> Dict[str, Any]:
        """Get statistics for a mode"""
        feedback = self.store.get_mode_feedback(mode)
        
        if not feedback:
            return {
                "mode": mode,
                "total_ratings": 0,
                "average_rating": 0,
                "helpful_count": 0,
                "unhelpful_count": 0,
                "neutral_count": 0,
                "helpfulness_percentage": 0
            }
        
        ratings = [msg["rating"] for msg in feedback if "rating" in msg]
        helpful = sum(1 for r in ratings if r == 1)
        unhelpful = sum(1 for r in ratings if r == -1)
        neutral = sum(1 for r in ratings if r == 0)
        
        avg_rating = statistics.mean(ratings) if ratings else 0
        helpfulness_pct = (helpful / len(ratings) * 100) if ratings else 0
        
        return {
            "mode": mode,
            "total_ratings": len(feedback),
            "average_rating": round(avg_rating, 2),
            "helpful_count": helpful,
            "unhelpful_count": unhelpful,
            "neutral_count": neutral,
            "helpfulness_percentage": round(helpfulness_pct, 1)
        }
    
    def get_user_stats(self, user_id: str) -> Dict[str, Any]:
        """Get statistics for a user's feedback"""
        feedback = self.store.get_user_feedback(user_id)
        
        if not feedback:
            return {
                "user_id": user_id,
                "total_feedback": 0,
                "modes_used": []
            }
        
        modes = {}
        for msg in feedback:
            mode = msg.get("mode", "unknown")
            if mode not in modes:
                modes[mode] = {"count": 0, "ratings": []}
            modes[mode]["count"] += 1
            modes[mode]["ratings"].append(msg.get("rating", 0))
        
        mode_summary = {}
        for mode, data in modes.items():
            ratings = data["ratings"]
            mode_summary[mode] = {
                "count": data["count"],
                "average_rating": round(statistics.mean(ratings), 2) if ratings else 0
            }
        
        return {
            "user_id": user_id,
            "total_feedback": len(feedback),
            "modes_used": list(modes.keys()),
            "mode_summary": mode_summary
        }
    
    def get_top_rated_responses(self, mode: Optional[str] = None, top_k: int = 5) -> List[Dict]:
        """Get top-rated responses"""
        feedback = self.store.get_mode_feedback(mode) if mode else self.store.get_all_feedback()
        
        helpful_feedback = [msg for msg in feedback if msg.get("rating") == 1]
        
        return sorted(
            helpful_feedback,
            key=lambda x: x.get("timestamp", ""),
            reverse=True
        )[:top_k]
    
    def get_low_rated_responses(self, mode: Optional[str] = None, top_k: int = 5) -> List[Dict]:
        """Get low-rated responses that need improvement"""
        feedback = self.store.get_mode_feedback(mode) if mode else self.store.get_all_feedback()
        
        unhelpful_feedback = [msg for msg in feedback if msg.get("rating") == -1]
        
        return sorted(
            unhelpful_feedback,
            key=lambda x: x.get("timestamp", ""),
            reverse=True
        )[:top_k]
    
    def get_all_stats(self) -> Dict[str, Any]:
        """Get overall statistics"""
        all_feedback = self.store.get_all_feedback()
        
        if not all_feedback:
            return {
                "total_feedback": 0,
                "modes": {},
                "overall_average": 0
            }
        
        modes = set(msg.get("mode") for msg in all_feedback if "mode" in msg)
        mode_stats = {mode: self.get_mode_stats(mode) for mode in modes}
        
        all_ratings = [msg.get("rating", 0) for msg in all_feedback if "rating" in msg]
        overall_avg = statistics.mean(all_ratings) if all_ratings else 0
        
        return {
            "total_feedback": len(all_feedback),
            "modes": mode_stats,
            "overall_average": round(overall_avg, 2),
            "unique_users": len(set(msg.get("user_id") for msg in all_feedback))
        }
    
    def export_feedback(self, format: str = "json") -> Dict:
        """Export feedback data"""
        if format == "json":
            return {
                "feedback": self.store.get_all_feedback(),
                "stats": self.get_all_stats(),
                "exported_at": datetime.now().isoformat()
            }
        else:
            return {"error": f"Unsupported format: {format}"}


# Global feedback service instance
_feedback_service = None


def get_feedback_service(storage_dir: str = "backend/feedback_data") -> FeedbackService:
    """Get or create feedback service instance"""
    global _feedback_service
    if _feedback_service is None:
        _feedback_service = FeedbackService(storage_dir)
    return _feedback_service


def submit_message_feedback(message_id: str, user_id: str, rating: int, 
                           mode: str, content: str = "") -> Dict:
    """Submit feedback for a message"""
    service = get_feedback_service()
    return service.submit_feedback(message_id, user_id, rating, mode, content)


def get_mode_stats(mode: str) -> Dict:
    """Get stats for a mode"""
    service = get_feedback_service()
    return service.get_mode_stats(mode)


def get_all_feedback_stats() -> Dict:
    """Get overall feedback stats"""
    service = get_feedback_service()
    return service.get_all_stats()
