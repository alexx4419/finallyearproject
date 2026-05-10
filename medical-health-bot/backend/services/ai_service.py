import requests
from config import Config

OPENROUTER_API_KEY = Config.OPENROUTER_API_KEY


def get_ai_response(message, context=None):
    try:
        # 🔐 System prompt (controls OUTPUT, not input)
        system_prompt = """
        You are a medical AI assistant.

        Rules:
        - Answer any user question
        - Provide general medical guidance only
        - DO NOT give dangerous or prescription-only advice
        - If serious condition → suggest consulting a doctor
        - Keep answers clear, helpful, and simple
        """

        messages = [
            {"role": "system", "content": system_prompt}
        ]

        if context:
            messages.append({
                "role": "system",
                "content": f"Context: {context}"
            })

        # ✅ USER INPUT IS NOT RESTRICTED
        messages.append({
            "role": "user",
            "content": message
        })

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:5173",
                "X-OpenRouter-Title": "Medical Health Bot"
            },
            json={
                "model": "openai/gpt-4o-mini",  # ✅ safer model
                "messages": messages
            }
        )

        data = response.json()

        # 🔍 DEBUG (keep this for now)
        print("AI RAW RESPONSE:", data)

        # ❌ If API failed
        if "choices" not in data:
            error_msg = data.get("error", {}).get("message", "Unknown error")
            return f"⚠️ AI Error: {error_msg}"

        # ✅ Normal response
        reply = data["choices"][0]["message"]["content"]
        return reply

    except Exception as e:
        return f"⚠️ Server Error: {str(e)}"

def extract_text_from_image_ai(base64_image: str) -> str:
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Extract all the text from this medical report image exactly as written. If there's no text, say 'No readable text found.'"},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                        ]
                    }
                ]
            }
        )
        data = response.json()
        if "choices" in data:
            return data["choices"][0]["message"]["content"]
        return ""
    except Exception as e:
        return f"[Image Extraction Error: {str(e)}]"

def analyze_medical_report(text: str) -> dict:
    try:
        system_prompt = """
        You are a medical AI analyzer. Read the provided medical report and return a JSON object with EXACTLY these keys:
        - "summary" (string: a brief 2-3 sentence summary of the report)
        - "key_findings" (list of objects, each with "name" (string), "value" (string), "unit" (string, optional))
        - "recommendations" (list of strings: actionable advice or 'Consult a doctor')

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
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text}
                ]
            }
        )
        
        data = response.json()
        if "choices" in data:
            content = data["choices"][0]["message"]["content"]
            import json
            return json.loads(content)
        
        return {}
    except Exception as e:
        print("Analysis error:", e)
        return {}