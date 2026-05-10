from flask import Blueprint, request, jsonify
from utils.location_helper import reverse_geocode, get_location_health_advice
from utils.validators import validate_coordinates
import requests
import math

location_bp = Blueprint('location', __name__)

# 🔥 MULTIPLE OSM SERVERS (fallback)
OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter"
]


# 🔥 DISTANCE CALCULATION (HAVERSINE)
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in km

    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(R * c, 2)


# 🔥 FETCH NEARBY DOCTORS
def get_nearby_doctors(lat, lon):
    query = f"""
    [out:json][timeout:25];
    (
      node["amenity"~"hospital|clinic|doctors|pharmacy"](around:4000,{lat},{lon});
      node["healthcare"](around:4000,{lat},{lon});
    );
    out body;
    """

    for url in OVERPASS_URLS:
        try:
            print(f"🌐 Trying OSM server: {url}")

            response = requests.post(
                url,
                data=query,
                headers={"User-Agent": "health-bot"}
            )

            if response.status_code != 200:
                print("❌ OSM HTTP ERROR:", response.status_code)
                continue

            print("OSM RAW RESPONSE:", response.text[:150])

            data = response.json()
            doctors = []

            for el in data.get("elements", [])[:10]:
                tags = el.get("tags", {})

                el_lat = el.get("lat")
                el_lon = el.get("lon")

                if el_lat is None or el_lon is None:
                    continue

                distance = calculate_distance(lat, lon, el_lat, el_lon)

                doctors.append({
                    "name": tags.get("name") or tags.get("operator") or "Nearby Medical Facility",
                    "type": tags.get("amenity") or tags.get("healthcare") or "medical",
                    "address": tags.get("addr:full") or tags.get("addr:street") or "Nearby",
                    "lat": el_lat,
                    "lon": el_lon,
                    "distance": distance
                })

            # 🔥 SORT BY DISTANCE
            doctors = sorted(doctors, key=lambda x: x["distance"])

            if doctors:
                return doctors[:6]

        except Exception as e:
            print("🔥 OSM ERROR:", e)
            continue

    # 🔥 FALLBACK IF API FAILS
    return [
        {
            "name": "Nearby Clinic",
            "type": "medical",
            "address": "Try again later",
            "distance": 0
        }
    ]


# 🔥 MAIN ROUTE
@location_bp.route("/advice", methods=["POST"])
def location_advice():
    data = request.json
    lat = data.get("latitude")
    lon = data.get("longitude")

    if not validate_coordinates(lat, lon):
        return jsonify({"error": "Invalid coordinates"}), 400

    location = reverse_geocode(lat, lon)

    if "error" in location:
        return jsonify(location), 500

    city = location.get("city")
    country = location.get("country")

    advice = get_location_health_advice(city, country)

    doctors = get_nearby_doctors(lat, lon)

    return jsonify({
        "location": location,
        "advice": advice,
        "doctors": doctors
    })