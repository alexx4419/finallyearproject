import requests


def reverse_geocode(lat, lon):
    """
    Convert lat/lon to readable location (city, country)
    Uses OpenStreetMap Nominatim API
    """
    try:
        url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}"
        response = requests.get(url, headers={"User-Agent": "health-bot"})
        data = response.json()

        address = data.get("address", {})
        return {
            "city": address.get("city") or address.get("town"),
            "state": address.get("state"),
            "country": address.get("country")
        }

    except Exception as e:
        return {"error": str(e)}


def get_location_health_advice(city=None, country=None):
    """
    Basic health advice based on region
    (extend with weather API later)
    """
    if not city:
        return "Stay hydrated and maintain a balanced diet."

    advice_map = {
        "Delhi": "High pollution area. Wear masks and avoid outdoor activity.",
        "Mumbai": "Humid climate. Stay hydrated and avoid street food.",
        "Bangalore": "Moderate climate. Good for outdoor exercise.",
    }

    return advice_map.get(city, "Maintain general hygiene and hydration.")