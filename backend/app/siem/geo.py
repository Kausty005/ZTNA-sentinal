"""
Geo-location resolution and Haversine velocity calculation for Impossible Travel detection.
"""
from typing import Dict, Any, Optional, Tuple
import math

EARTH_RADIUS_KM = 6371.0
MAX_COMMERCIAL_FLIGHT_KMH = 950.0
SIMULTANEOUS_TELEPORT_MIN_KM = 100.0

# Representative geographic coordinates (latitude, longitude, default city)
GEO_CATALOG: Dict[str, Tuple[float, float, str]] = {
    "united states": (40.7128, -74.0060, "New York"),
    "us": (40.7128, -74.0060, "New York"),
    "usa": (40.7128, -74.0060, "New York"),
    "new york": (40.7128, -74.0060, "New York"),
    "san francisco": (37.7749, -122.4194, "San Francisco"),
    "canada": (43.6532, -79.3832, "Toronto"),
    "ca": (43.6532, -79.3832, "Toronto"),
    "united kingdom": (51.5074, -0.1278, "London"),
    "uk": (51.5074, -0.1278, "London"),
    "gb": (51.5074, -0.1278, "London"),
    "london": (51.5074, -0.1278, "London"),
    "france": (48.8566, 2.3522, "Paris"),
    "fr": (48.8566, 2.3522, "Paris"),
    "germany": (50.1109, 8.6821, "Frankfurt"),
    "de": (50.1109, 8.6821, "Frankfurt"),
    "belgium": (50.8503, 4.3517, "Brussels"),
    "be": (50.8503, 4.3517, "Brussels"),
    "netherlands": (52.3676, 4.9041, "Amsterdam"),
    "nl": (52.3676, 4.9041, "Amsterdam"),
    "india": (19.0760, 72.8777, "Mumbai"),
    "in": (19.0760, 72.8777, "Mumbai"),
    "japan": (35.6762, 139.6503, "Tokyo"),
    "jp": (35.6762, 139.6503, "Tokyo"),
    "tokyo": (35.6762, 139.6503, "Tokyo"),
    "singapore": (1.3521, 103.8198, "Singapore"),
    "sg": (1.3521, 103.8198, "Singapore"),
    "australia": (-33.8688, 151.2093, "Sydney"),
    "au": (-33.8688, 151.2093, "Sydney"),
    "brazil": (-23.5505, -46.6333, "Sao Paulo"),
    "br": (-23.5505, -46.6333, "Sao Paulo"),
    "russia": (55.7558, 37.6173, "Moscow"),
    "ru": (55.7558, 37.6173, "Moscow"),
    "china": (39.9042, 116.4074, "Beijing"),
    "cn": (39.9042, 116.4074, "Beijing"),
    "uae": (25.2048, 55.2708, "Dubai"),
    "south africa": (-26.2041, 28.0473, "Johannesburg"),
    "za": (-26.2041, 28.0473, "Johannesburg"),
    "south korea": (37.5665, 126.9780, "Seoul"),
    "kr": (37.5665, 126.9780, "Seoul"),
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance in kilometers between two WGS84 points."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * (math.sin(d_lambda / 2.0) ** 2)
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return round(EARTH_RADIUS_KM * c, 2)


def resolve_geo(
    country: str,
    city: Optional[str] = None,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
) -> Dict[str, Any]:
    """Resolve country/city to representative coordinates when explicit coordinates are absent."""
    if lat is not None and lon is not None:
        return {
            "country": country,
            "city": city or country,
            "lat": float(lat),
            "lon": float(lon),
            "estimated": False,
        }

    if city and city.strip().lower() in GEO_CATALOG:
        c_lat, c_lon, c_name = GEO_CATALOG[city.strip().lower()]
        return {
            "country": country,
            "city": c_name,
            "lat": c_lat,
            "lon": c_lon,
            "estimated": True,
        }

    key = (country or "").strip().lower()
    if key in GEO_CATALOG:
        c_lat, c_lon, c_name = GEO_CATALOG[key]
        return {
            "country": country,
            "city": city or c_name,
            "lat": c_lat,
            "lon": c_lon,
            "estimated": True,
        }

    return {
        "country": country,
        "city": city or country,
        "lat": None,
        "lon": None,
        "estimated": False,
    }


def evaluate_travel_feasibility(
    prev_loc: Dict[str, Any],
    curr_geo: Dict[str, Any],
    time_diff_seconds: float,
) -> Dict[str, Any]:
    """
    Evaluate whether travel between two locations in `time_diff_seconds` is physically feasible.
    Uses Haversine distance and commercial flight speed ceiling (950 km/h).
    """
    time_diff_hours = max(time_diff_seconds / 3600.0, 1.0 / 3600.0)
    prev_lat, prev_lon = prev_loc.get("lat"), prev_loc.get("lon")
    curr_lat, curr_lon = curr_geo.get("lat"), curr_geo.get("lon")

    if prev_lat is not None and prev_lon is not None and curr_lat is not None and curr_lon is not None:
        distance_km = haversine_km(prev_lat, prev_lon, curr_lat, curr_lon)
        required_speed_kmh = round(distance_km / time_diff_hours, 1)
        is_impossible = (
            distance_km >= SIMULTANEOUS_TELEPORT_MIN_KM
            and required_speed_kmh > MAX_COMMERCIAL_FLIGHT_KMH
        )
        return {
            "is_impossible": is_impossible,
            "distance_km": distance_km,
            "time_diff_minutes": round(time_diff_seconds / 60.0, 2),
            "required_speed_kmh": required_speed_kmh,
            "max_feasible_kmh": MAX_COMMERCIAL_FLIGHT_KMH,
        }

    # Fallback if coordinates are unknown for a custom country string
    different_country = (
        (prev_loc.get("country") or "").strip().lower()
        != (curr_geo.get("country") or "").strip().lower()
    )
    is_impossible = different_country and time_diff_hours < 2.0
    return {
        "is_impossible": is_impossible,
        "distance_km": None,
        "time_diff_minutes": round(time_diff_seconds / 60.0, 2),
        "required_speed_kmh": None,
        "max_feasible_kmh": MAX_COMMERCIAL_FLIGHT_KMH,
    }
