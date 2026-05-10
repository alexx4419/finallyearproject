import requests
import json
from config import Config

OPENROUTER_API_KEY = Config.OPENROUTER_API_KEY

def recommend_medicine(condition):
    try:
        prompt = f"""
        List up to 3 common over-the-counter medicines or general recommendations for the condition: "{condition}".
        Return a JSON object with a single key "medicines", which is a list of objects.
        Each object must have exactly these keys:
        - "name" (string: medicine name)
        - "usage" (string: what it is used for)
        - "dosage" (string: general dosage instructions)
        - "precautions" (string: basic safety warnings or precautions)

        Return ONLY valid JSON.
        """

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "openai/gpt-4o-mini",
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": "You are a helpful medical assistant."},
                    {"role": "user", "content": prompt}
                ]
            }
        )

        data = response.json()
        if "choices" in data:
            content = data["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            return {"data": parsed.get("medicines", [])}

        return {"data": []}

    except Exception as e:
        return {"error": str(e)}