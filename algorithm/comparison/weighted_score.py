import math
from typing import List, Dict, Any


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points on Earth (km)."""
    R = 6371
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (math.sin(delta_lat / 2) ** 2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def normalize(value: float, min_val: float, max_val: float) -> float:
    """Normalize value to [0, 1] range."""
    if max_val == min_val:
        return 0.5
    return (value - min_val) / (max_val - min_val)


def recommend_weighted(user: Dict[str, Any], stations: List[Dict[str, Any]],
                      time_slot: str = "peak") -> List[Dict[str, Any]]:
    """
    Recommend charging stations using weighted scoring method.

    Combines price, distance, and service quality with user preferences.

    Args:
        user: User profile with price_sensitivity, origin_latitude, origin_longitude
        stations: List of charging station dictionaries
        time_slot: Current time slot ("peak", "flat", or "valley")

    Returns:
        List of stations sorted by weighted score (higher is better),
        with weighted_score and component scores added
    """
    price_field = f"price_{time_slot}"
    user_lat = user["origin_latitude"]
    user_lon = user["origin_longitude"]
    price_sensitivity = user.get("price_sensitivity", 0.5)

    # Calculate raw scores for each station
    stations_with_scores = []
    prices = []
    distances = []

    for station in stations:
        price = station.get(price_field, station.get("price_peak", 1.0))
        distance = haversine_distance(
            user_lat, user_lon,
            station["latitude"], station["longitude"]
        )
        service = station.get("service_score", 3.0)

        station_copy = station.copy()
        station_copy["_raw_price"] = price
        station_copy["_raw_distance"] = distance
        station_copy["_raw_service"] = service
        stations_with_scores.append(station_copy)

        prices.append(price)
        distances.append(distance)

    if not stations_with_scores:
        return []

    # Get min/max for normalization
    min_price, max_price = min(prices), max(prices)
    min_dist, max_dist = min(distances), max(distances)

    # Calculate weighted scores
    for station in stations_with_scores:
        # Normalize: lower price/distance is better, higher service is better
        norm_price = 1 - normalize(station["_raw_price"], min_price, max_price)
        norm_distance = 1 - normalize(station["_raw_distance"], min_dist, max_dist)
        norm_service = normalize(station["_raw_service"], 1.0, 5.0)

        # Weighted combination
        # Price sensitivity affects how much we prioritize low price
        # Distance is always important for feasibility
        # Service is a nice-to-have
        weighted_score = (
            price_sensitivity * norm_price +
            0.4 * norm_distance +
            0.3 * norm_service
        )

        station["weighted_score"] = round(weighted_score, 3)
        station["price_score"] = round(norm_price, 3)
        station["distance_score"] = round(norm_distance, 3)
        station["service_score"] = round(norm_service, 3)
        station["distance_km"] = round(station["_raw_distance"], 2)

        # Remove temporary raw values
        del station["_raw_price"]
        del station["_raw_distance"]
        del station["_raw_service"]

    # Sort by weighted score (descending)
    stations_with_scores.sort(key=lambda x: x["weighted_score"], reverse=True)

    return stations_with_scores
