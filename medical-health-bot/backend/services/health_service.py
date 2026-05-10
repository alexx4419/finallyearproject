"""
Health Service - BMI calculation, diet advice, health records management
"""

import os
import json
from typing import Dict, List, Any
from datetime import datetime


class BMICalculator:
    @staticmethod
    def calculate(height_cm: float, weight_kg: float) -> Dict[str, Any]:
        if height_cm <= 0 or weight_kg <= 0:
            return {"error": "Invalid height or weight"}
        height_m = height_cm / 100
        bmi = round(weight_kg / (height_m ** 2), 1)
        if bmi < 18.5:
            category, advice, color, risk = "Underweight", "You may need to gain weight. Consult a nutritionist for a healthy weight gain plan.", "blue", "low"
        elif bmi < 25:
            category, advice, color, risk = "Normal weight", "Great! Maintain your healthy weight with a balanced diet and regular exercise.", "green", "low"
        elif bmi < 30:
            category, advice, color, risk = "Overweight", "Consider reducing calorie intake and increasing physical activity. Consult your doctor.", "orange", "moderate"
        else:
            category, advice, color, risk = "Obese", "Please consult a doctor. Obesity increases risk of diabetes, heart disease, and other conditions.", "red", "high"
        return {
            "bmi": bmi,
            "category": category,
            "advice": advice,
            "color": color,
            "risk": risk,
            "healthy_weight_range": {
                "min": round(18.5 * (height_m ** 2), 1),
                "max": round(24.9 * (height_m ** 2), 1)
            }
        }


class DietAdvisor:
    DIET_PLANS = {
        "diabetes": {
            "name": "Diabetic-Friendly Diet",
            "foods_to_eat": ["Whole grains", "Leafy vegetables", "Lean proteins", "Legumes", "Low-fat dairy"],
            "foods_to_avoid": ["White rice", "Sugary drinks", "Refined sugar", "Processed foods"],
            "tips": ["Eat at regular intervals", "Monitor carbohydrate intake", "Choose low glycemic index foods"]
        },
        "hypertension": {
            "name": "DASH Diet (Heart-Healthy)",
            "foods_to_eat": ["Fruits", "Vegetables", "Whole grains", "Low-fat dairy", "Nuts and seeds"],
            "foods_to_avoid": ["High-sodium foods", "Red meat", "Added sugars", "Saturated fats"],
            "tips": ["Limit sodium to <2300mg/day", "Increase potassium intake", "Eat more fiber"]
        },
        "weight_loss": {
            "name": "Calorie-Deficit Diet",
            "foods_to_eat": ["Vegetables", "Lean protein", "Whole grains", "Fruits", "Water-rich foods"],
            "foods_to_avoid": ["Fried foods", "Sugary snacks", "Alcohol", "Processed foods"],
            "tips": ["Eat smaller frequent meals", "Drink water before meals", "Track calories daily"]
        },
        "general": {
            "name": "Balanced Healthy Diet",
            "foods_to_eat": ["All fruits and vegetables", "Whole grains", "Lean protein", "Healthy fats", "Dairy"],
            "foods_to_avoid": ["Excessive junk food", "Too much sugar", "Excess alcohol"],
            "tips": ["Eat a rainbow of vegetables", "Stay hydrated", "Limit processed foods"]
        }
    }

    MEAL_PLANS = {
        "diabetes": {
            "breakfast": "Oats with cinnamon + boiled eggs + green tea (no sugar)",
            "mid_morning": "Handful of walnuts + 1 small apple",
            "lunch": "Brown rice (small portion) + moong dal + mixed vegetable sabzi + curd",
            "evening": "Roasted chana + buttermilk",
            "dinner": "2 multigrain rotis + palak paneer + cucumber salad"
        },
        "hypertension": {
            "breakfast": "Oats porridge with banana + low-fat milk",
            "mid_morning": "Seasonal fruit + a handful of almonds",
            "lunch": "Brown rice + rajma + salad + curd (low sodium)",
            "evening": "Green tea + whole grain biscuits",
            "dinner": "2 rotis + vegetable curry + soup + salad"
        },
        "weight_loss": {
            "breakfast": "Vegetable omelette (2 eggs) + 1 whole wheat toast + black coffee",
            "mid_morning": "1 fruit (apple/orange)",
            "lunch": "Grilled chicken or paneer + salad + 1 small roti",
            "evening": "Green tea + handful of almonds",
            "dinner": "Soup + grilled vegetables + small portion of dal"
        },
        "general": {
            "breakfast": "Oats with fruits and nuts + 1 glass low-fat milk",
            "mid_morning": "Handful of almonds + seasonal fruit",
            "lunch": "Brown rice + dal + mixed vegetable sabzi + curd + salad",
            "evening": "Green tea + whole grain biscuits",
            "dinner": "2 rotis + sabzi + soup + salad"
        }
    }

    @staticmethod
    def get_advice(profile: Dict) -> Dict[str, Any]:
        conditions = profile.get("chronic_conditions", [])
        bmi_category = profile.get("bmi_category", "Normal weight")
        plan_key = "general"
        if isinstance(conditions, list):
            conditions_str = " ".join([str(c).lower() for c in conditions])
        else:
            conditions_str = str(conditions).lower()
        if "diabetes" in conditions_str:
            plan_key = "diabetes"
        elif "hypertension" in conditions_str or "blood pressure" in conditions_str:
            plan_key = "hypertension"
        elif bmi_category in ["Overweight", "Obese"]:
            plan_key = "weight_loss"
        plan = DietAdvisor.DIET_PLANS[plan_key]
        meal = DietAdvisor.MEAL_PLANS[plan_key]
        return {
            "diet_plan": plan,
            "meal_plan": meal,
            "personalized_for": conditions if conditions else ["General health"],
            "calories_target": "1800-2200 kcal/day (adjust based on activity level)",
            "water_intake": "8-10 glasses per day",
            "exercise_recommendation": "30 minutes moderate exercise, 5 days/week"
        }


class HealthRecordsManager:
    def __init__(self, storage_dir: str = "backend/health_records"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)

    def _get_file_path(self, user_id: str) -> str:
        safe_id = "".join(c for c in user_id if c.isalnum() or c in "-_")
        return os.path.join(self.storage_dir, f"{safe_id}.json")

    def get_records(self, user_id: str) -> List[Dict]:
        path = self._get_file_path(user_id)
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
        return []

    def add_record(self, user_id: str, record_type: str, data: Dict) -> Dict:
        records = self.get_records(user_id)
        new_record = {
            "id": len(records),
            "type": record_type,
            "data": data,
            "timestamp": datetime.now().isoformat(),
            "date": datetime.now().strftime("%Y-%m-%d")
        }
        records.append(new_record)
        path = self._get_file_path(user_id)
        with open(path, 'w') as f:
            json.dump(records, f, indent=2)
        return new_record

    def delete_record(self, user_id: str, record_id: int) -> bool:
        records = self.get_records(user_id)
        records = [r for r in records if r.get("id") != record_id]
        path = self._get_file_path(user_id)
        with open(path, 'w') as f:
            json.dump(records, f, indent=2)
        return True


# Global instances
_bmi_calculator = None
_diet_advisor = None
_health_records = None


def get_bmi_calculator() -> BMICalculator:
    global _bmi_calculator
    if _bmi_calculator is None:
        _bmi_calculator = BMICalculator()
    return _bmi_calculator


def get_diet_advisor() -> DietAdvisor:
    global _diet_advisor
    if _diet_advisor is None:
        _diet_advisor = DietAdvisor()
    return _diet_advisor


def get_health_records() -> HealthRecordsManager:
    global _health_records
    if _health_records is None:
        _health_records = HealthRecordsManager()
    return _health_records
