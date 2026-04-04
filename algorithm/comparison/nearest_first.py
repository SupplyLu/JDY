import math
from typing import List, Dict, Any


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points on Earth.

    Args:
        lat1, lon1: First point latitude and longitude in degrees
        lat2, lon2: Second point latitude and longitude in degrees

    Returns:
        Distance in kilometers
    """
    R = 6371  # Earth's radius in kilometers

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (math.sin(delta_lat / 2) ** 2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def recommend_nearest(user: Dict[str, Any], stations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Recommend charging stations sorted by distance (nearest first).

    Args:
        user: User profile with origin_latitude, origin_longitude, and range_km
        stations: List of charging station dictionaries

    Returns:
        List of stations sorted by distance, with distance_km added to each
    """
    user_lat = user["origin_latitude"]
    user_lon = user["origin_longitude"]
    max_range = user.get("range_km", float('inf'))

    # Calculate distance for each station and filter by range
    stations_with_distance = []
    for station in stations:
        distance = haversine_distance(
            user_lat, user_lon,
            station["latitude"], station["longitude"]
        )
        if distance <= max_range:
            station_copy = station.copy()
            station_copy["distance_km"] = round(distance, 2)
            stations_with_distance.append(station_copy)

    # Sort by distance
    stations_with_distance.sort(key=lambda x: x["distance_km"])

    return stations_with_distance
