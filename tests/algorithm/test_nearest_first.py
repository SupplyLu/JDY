from pathlib import Path
import json
import sys

sys.path.append(str(Path(__file__).resolve().parents[2]))

from algorithm.comparison.nearest_first import recommend_nearest


def test_recommend_nearest_returns_sorted_by_distance():
    """Test that nearest_first recommends stations sorted by distance."""
    user = {
        "origin_latitude": 39.9,
        "origin_longitude": 116.4,
        "range_km": 50
    }
    stations = [
        {"station_id": "S001", "latitude": 40.0, "longitude": 116.5, "name": "Far"},
        {"station_id": "S002", "latitude": 39.91, "longitude": 116.41, "name": "Near"},
        {"station_id": "S003", "latitude": 40.1, "longitude": 116.6, "name": "Farthest"}
    ]

    result = recommend_nearest(user, stations)

    assert len(result) == 3
    assert result[0]["station_id"] == "S002"
    assert result[2]["station_id"] == "S003"
    assert "distance_km" in result[0]


def test_recommend_nearest_filters_by_range():
    """Test that stations beyond user range are filtered out."""
    user = {
        "origin_latitude": 39.9,
        "origin_longitude": 116.4,
        "range_km": 10
    }
    stations = [
        {"station_id": "S001", "latitude": 39.91, "longitude": 116.41, "name": "Near"},
        {"station_id": "S002", "latitude": 41.0, "longitude": 117.0, "name": "TooFar"}
    ]

    result = recommend_nearest(user, stations)

    assert len(result) == 1
    assert result[0]["station_id"] == "S001"
