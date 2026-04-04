from typing import List, Dict, Any


def recommend_cheapest(user: Dict[str, Any], stations: List[Dict[str, Any]],
                      time_slot: str = "peak") -> List[Dict[str, Any]]:
    """
    Recommend charging stations sorted by price (cheapest first).

    Args:
        user: User profile (not used in this simple algorithm, but kept for API consistency)
        stations: List of charging station dictionaries
        time_slot: Current time slot ("peak", "flat", or "valley")

    Returns:
        List of stations sorted by current price, with current_price added to each
    """
    price_field = f"price_{time_slot}"

    stations_with_price = []
    for station in stations:
        current_price = station.get(price_field, station.get("price_peak", 1.0))
        station_copy = station.copy()
        station_copy["current_price"] = round(current_price, 2)
        stations_with_price.append(station_copy)

    # Sort by price
    stations_with_price.sort(key=lambda x: x["current_price"])

    return stations_with_price
