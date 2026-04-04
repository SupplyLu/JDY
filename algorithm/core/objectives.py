import math
from typing import List, Dict, Any, Union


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
    return max(0.0, min(1.0, (value - min_val) / (max_val - min_val)))


def calculate_system_cost(user: Dict[str, Any], station: Dict[str, Any],
                        grid: Dict[str, Any], time_slot: str) -> float:
    """
    Calculate f1: System Cost.
    C = alpha * price + beta * queue_time + gamma * grid_load_cost
    """
    alpha, beta, gamma = 1.0, 5.0, 10.0

    # Electricity cost
    price_field = f"price_{time_slot}"
    price = station.get(price_field, station.get("price_peak", 1.0))
    energy_needed_kwh = user.get("battery_capacity", 60) * user.get("expected_charge_ratio", 0.5)
    electricity_cost = price * energy_needed_kwh

    # Queue cost
    queue_count = station.get("queue_count", 0)
    total_piles = station.get("total_piles", 1)
    # Estimate waiting time (hours), assuming 0.5h per charging session
    waiting_time_h = (queue_count / total_piles) * 0.5
    queue_cost = waiting_time_h * 50  # 50 yuan per hour value of time

    # Grid cost
    grid_dispatch_cost = grid.get("dispatch_cost", 0.1)
    # Higher load level means higher regulation penalty
    grid_cost = grid_dispatch_cost * energy_needed_kwh * 2

    return electricity_cost + beta * queue_cost + gamma * grid_cost


def calculate_user_satisfaction(user: Dict[str, Any], station: Dict[str, Any],
                              distance_km: float) -> float:
    """
    Calculate f2: User Satisfaction.
    S = delta * (1 - anxiety) + epsilon * convenience + zeta * service_quality
    """
    # 1. Anxiety (Lower battery level = higher anxiety)
    battery_level = user.get("battery_level", 50)
    # Anxiety increases exponentially as battery drops below 20%
    anxiety = 0.0
    if battery_level < 30:
        anxiety = (30 - battery_level) / 30

    # 2. Convenience (Lower distance, more available piles = higher convenience)
    dist_score = 1 - normalize(distance_km, 0, 50)
    pile_ratio = station.get("available_piles", 0) / station.get("total_piles", 1)
    convenience = 0.6 * dist_score + 0.4 * pile_ratio

    # 3. Service quality
    service_quality = normalize(station.get("service_score", 4.0), 3.0, 5.0)

    # Weights
    delta, epsilon, zeta = 0.4, 0.4, 0.2
    satisfaction = delta * (1 - anxiety) + epsilon * convenience + zeta * service_quality

    return round(satisfaction, 3)


def calculate_accessibility_rate(user: Dict[str, Any], distance_km: float,
                               grid_load: str) -> float:
    """
    Calculate f3: Accessibility Rate.
    Probability that the user can successfully reach and charge at the station.
    """
    # Range feasibility
    range_km = user.get("range_km", 100)
    range_safety_factor = 1.0
    if distance_km > range_km:
        range_safety_factor = 0.0
    elif distance_km > range_km * 0.8:
        # Penalize if it's cutting it close
        range_safety_factor = (range_km - distance_km) / (range_km * 0.2)

    # Grid accessibility (potential load shedding or power limits)
    grid_factor = 1.0
    if grid_load == "high":
        grid_factor = 0.7
    elif grid_load == "critical":
        grid_factor = 0.3

    # Combine factors
    accessibility = range_safety_factor * grid_factor
    return round(accessibility, 3)


def evaluate_recommendation(user: Dict[str, Any],
                          stations: Union[List[Dict[str, Any]], Dict[str, Any]],
                          grid: Dict[str, Any],
                          time_slot: str) -> Union[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Evaluate a recommendation or a list of recommendations against the three objectives.
    """
    is_list = isinstance(stations, list)
    station_list = stations if is_list else [stations]

    user_lat = user["origin_latitude"]
    user_lon = user["origin_longitude"]
    grid_load = grid.get("load_level", "medium")

    evaluated_stations = []
    for station in station_list:
        distance = haversine_distance(
            user_lat, user_lon,
            station["latitude"], station["longitude"]
        )

        sys_cost = calculate_system_cost(user, station, grid, time_slot)
        satisfaction = calculate_user_satisfaction(user, station, distance)
        accessibility = calculate_accessibility_rate(user, distance, grid_load)

        evaluated = station.copy()
        evaluated["system_cost"] = round(sys_cost, 2)
        evaluated["user_satisfaction"] = satisfaction
        evaluated["accessibility_rate"] = accessibility
        evaluated["distance_km"] = round(distance, 2)

        evaluated_stations.append(evaluated)

    return evaluated_stations if is_list else evaluated_stations[0]
