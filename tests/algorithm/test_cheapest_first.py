from pathlib import Path
import json
import sys

sys.path.append(str(Path(__file__).resolve().parents[2]))

from algorithm.comparison.cheapest_first import recommend_cheapest


def test_recommend_cheapest_returns_sorted_by_price():
    """Test that cheapest_first recommends stations sorted by current price."""
    user = {
        "origin_latitude": 39.9,
        "origin_longitude": 116.4,
        "time_preference": "peak"
    }
    stations = [
        {"station_id": "S001", "latitude": 39.9, "longitude": 116.4,
         "price_peak": 1.5, "price_flat": 0.8, "price_valley": 0.4, "name": "Mid"},
        {"station_id": "S002", "latitude": 39.9, "longitude": 116.4,
         "price_peak": 1.2, "price_flat": 0.7, "price_valley": 0.3, "name": "Cheap"},
        {"station_id": "S003", "latitude": 39.9, "longitude": 116.4,
         "price_peak": 1.8, "price_flat": 1.0, "price_valley": 0.5, "name": "Expensive"}
    ]

    result = recommend_cheapest(user, stations, time_slot="peak")

    assert len(result) == 3
    assert result[0]["station_id"] == "S002"
    assert result[2]["station_id"] == "S003"
    assert "current_price" in result[0]


def test_recommend_cheapest_considers_time_slot():
    """Test that price is selected based on time slot."""
    user = {"origin_latitude": 39.9, "origin_longitude": 116.4, "time_preference": "valley"}
    stations = [
        {"station_id": "S001", "latitude": 39.9, "longitude": 116.4,
         "price_peak": 1.5, "price_flat": 0.8, "price_valley": 0.3}
    ]

    result = recommend_cheapest(user, stations, time_slot="valley")

    assert result[0]["current_price"] == 0.3
