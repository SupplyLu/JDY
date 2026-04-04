from pathlib import Path
import sys
import json

sys.path.append(str(Path(__file__).resolve().parents[2]))

from algorithm.core.objectives import (
    calculate_system_cost,
    calculate_user_satisfaction,
    calculate_accessibility_rate,
    evaluate_recommendation
)


def test_calculate_system_cost_combines_price_queue_and_grid():
    """Test that system cost combines electricity price, queue cost, and grid cost."""
    user = {
        "battery_capacity": 60,
        "battery_level": 30,  # 30% charged, needs 70%
        "expected_charge_ratio": 0.5  # Charge to 80%
    }
    station = {
        "price_peak": 1.5,
        "queue_count": 5,
        "total_piles": 10
    }
    grid = {
        "load_level": "high",
        "dispatch_cost": 0.2
    }
    time_slot = "peak"

    cost = calculate_system_cost(user, station, grid, time_slot)

    assert isinstance(cost, float)
    assert cost > 0
    # Should include electricity cost component
    # Energy needed: 60kWh * 0.5 = 30kWh
    # Price: 1.5/kWh
    # Electric cost alone: 45 yuan
    assert cost >= 30 * 1.5  # At minimum electricity cost


def test_calculate_user_satisfaction_considers_anxiety_convenience_service():
    """Test that user satisfaction considers multiple factors."""
    user = {
        "battery_level": 20,  # Low battery = high anxiety
        "range_km": 80,
        "origin_latitude": 39.9,
        "origin_longitude": 116.4
    }
    station = {
        "latitude": 39.91,
        "longitude": 116.41,
        "service_score": 4.5,
        "available_piles": 3,
        "total_piles": 8
    }
    distance_km = 2.0

    satisfaction = calculate_user_satisfaction(user, station, distance_km)

    assert isinstance(satisfaction, float)
    assert 0 <= satisfaction <= 1  # Should be normalized


def test_calculate_accessibility_rate_based_on_feasibility():
    """Test that accessibility rate reflects whether station is reachable and usable."""
    user = {
        "battery_level": 20,
        "range_km": 80
    }
    station_distance = 50  # Within range
    grid_load = "medium"

    accessibility = calculate_accessibility_rate(user, station_distance, grid_load)

    assert isinstance(accessibility, float)
    assert 0 <= accessibility <= 1

    # Test extreme case: out of range
    station_distance_far = 150  # Beyond 80km range
    accessibility_far = calculate_accessibility_rate(user, station_distance_far, grid_load)
    assert accessibility_far < accessibility  # Should be lower


def test_evaluate_recommendation_returns_all_three_objectives():
    """Test that evaluation returns all three objective values."""
    user = {
        "vehicle_id": "V001",
        "battery_capacity": 60,
        "battery_level": 30,
        "expected_charge_ratio": 0.5,
        "range_km": 200,
        "origin_latitude": 39.9,
        "origin_longitude": 116.4
    }
    station = {
        "station_id": "S001",
        "latitude": 39.91,
        "longitude": 116.41,
        "price_peak": 1.5,
        "available_piles": 3,
        "total_piles": 8,
        "queue_count": 2,
        "service_score": 4.0
    }
    grid = {"load_level": "medium", "dispatch_cost": 0.1}
    time_slot = "peak"

    result = evaluate_recommendation(user, station, grid, time_slot)

    assert "system_cost" in result
    assert "user_satisfaction" in result
    assert "accessibility_rate" in result
    assert "station_id" in result
    assert result["station_id"] == "S001"


def test_evaluate_multiple_stations_returns_list():
    """Test evaluating multiple stations at once."""
    user = {"battery_capacity": 60, "battery_level": 30, "expected_charge_ratio": 0.5,
            "range_km": 200, "origin_latitude": 39.9, "origin_longitude": 116.4}
    stations = [
        {"station_id": "S001", "latitude": 39.91, "longitude": 116.41,
         "price_peak": 1.5, "available_piles": 3, "total_piles": 8,
         "queue_count": 2, "service_score": 4.0},
        {"station_id": "S002", "latitude": 40.0, "longitude": 116.5,
         "price_peak": 1.2, "available_piles": 1, "total_piles": 6,
         "queue_count": 5, "service_score": 3.5}
    ]
    grid = {"load_level": "medium", "dispatch_cost": 0.1}
    time_slot = "peak"

    results = evaluate_recommendation(user, stations, grid, time_slot)

    assert isinstance(results, list)
    assert len(results) == 2
    assert all("system_cost" in r for r in results)
