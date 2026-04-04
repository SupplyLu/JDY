from pathlib import Path
import json
import sys

sys.path.append(str(Path(__file__).resolve().parents[2]))

from algorithm.comparison.weighted_score import recommend_weighted


def test_recommend_weighted_combines_multiple_factors():
    """Test that weighted_score combines price, distance, and service."""
    user = {
        "origin_latitude": 39.9,
        "origin_longitude": 116.4,
        "time_preference": "peak",
        "price_sensitivity": 0.7
    }
    stations = [
        {"station_id": "S001", "latitude": 39.9, "longitude": 116.4,
         "price_peak": 1.5, "service_score": 3.0, "name": "CheapBadService"},
        {"station_id": "S002", "latitude": 39.9, "longitude": 116.4,
         "price_peak": 1.8, "service_score": 5.0, "name": "ExpensiveGoodService"},
        {"station_id": "S003", "latitude": 40.0, "longitude": 116.5,
         "price_peak": 1.5, "service_score": 4.0, "name": "Far"}
    ]

    result = recommend_weighted(user, stations, time_slot="peak")

    assert len(result) == 3
    # Check that scores are calculated and sorted
    assert "weighted_score" in result[0]
    assert result[0]["weighted_score"] >= result[1]["weighted_score"]


def test_recommend_weighted_respects_user_price_sensitivity():
    """Test that price-sensitive users get cheaper recommendations ranked higher."""
    user = {"origin_latitude": 39.9, "origin_longitude": 116.4,
            "price_sensitivity": 1.0, "time_preference": "peak"}
    stations = [
        {"station_id": "S001", "latitude": 39.9, "longitude": 116.4,
         "price_peak": 1.0, "service_score": 3.0},
        {"station_id": "S002", "latitude": 39.9, "longitude": 116.4,
         "price_peak": 2.0, "service_score": 5.0}
    ]

    result = recommend_weighted(user, stations, time_slot="peak")

    # With high price sensitivity, cheaper station should win
    assert result[0]["station_id"] == "S001"
