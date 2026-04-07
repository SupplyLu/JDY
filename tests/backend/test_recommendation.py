import pytest
from httpx import AsyncClient, ASGITransport
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from app.main import app
from app.services.data_fusion import data_service


@pytest.mark.asyncio
async def test_post_recommend_returns_recommendations():
    """Test that POST /recommend returns charging station recommendations."""
    request_data = {
        "origin_latitude": 39.9,
        "origin_longitude": 116.4,
        "destination_latitude": 40.0,
        "destination_longitude": 116.5,
        "battery_level": 30,
        "battery_capacity": 60,
        "expected_charge_ratio": 0.5,
        "time_preference": "peak"
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/recommend", json=request_data)

    assert response.status_code == 200
    data = response.json()
    assert "recommendations" in data
    assert "user_id" in data

    # Check recommendation structure if any returned
    if len(data["recommendations"]) > 0:
        rec = data["recommendations"][0]
        assert "station_id" in rec
        assert "system_cost" in rec
        assert "user_satisfaction" in rec
        assert "accessibility_rate" in rec


@pytest.mark.asyncio
async def test_post_recommend_with_algorithm_selection():
    """Test that algorithm parameter selects different algorithms."""
    request_data = {
        "origin_latitude": 39.9,
        "origin_longitude": 116.4,
        "battery_level": 30,
        "battery_capacity": 60,
        "expected_charge_ratio": 0.5
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test NSGA-III
        response_nsga3 = await client.post(
            "/api/v1/recommend?algorithm=nsga3",
            json=request_data
        )
        assert response_nsga3.status_code == 200

        # Test NSGA-II
        response_nsga2 = await client.post(
            "/api/v1/recommend?algorithm=nsga2",
            json=request_data
        )
        assert response_nsga2.status_code == 200

        # Test nearest
        response_nearest = await client.post(
            "/api/v1/recommend?algorithm=nearest",
            json=request_data
        )
        assert response_nearest.status_code == 200


@pytest.mark.asyncio
async def test_post_recommend_uses_city_matched_stations_for_shanghai_request():
    """Test that Shanghai-centered requests return only Shanghai stations."""
    shanghai_station = next(
        station for station in data_service.get_all_stations() if station.get("city") == "shanghai"
    )
    request_data = {
        "origin_latitude": shanghai_station["latitude"],
        "origin_longitude": shanghai_station["longitude"],
        "destination_latitude": shanghai_station["latitude"],
        "destination_longitude": shanghai_station["longitude"],
        "battery_level": 30,
        "battery_capacity": 60,
        "expected_charge_ratio": 0.5,
        "time_preference": "peak",
        "price_sensitivity": 0.5,
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/recommend?algorithm=nearest",
            json=request_data,
        )

    assert response.status_code == 200
    data = response.json()
    assert data["recommendations"]
    recommended_ids = {item["station_id"] for item in data["recommendations"]}
    recommended_stations = [data_service.get_station(station_id) for station_id in recommended_ids]
    assert all(station is not None for station in recommended_stations)
    assert all(station["city"] == "shanghai" for station in recommended_stations)


@pytest.mark.asyncio
async def test_post_recommend_invalid_request():
    """Test that invalid request returns 422."""
    request_data = {
        "origin_latitude": "invalid",  # Should be float
        "origin_longitude": 116.4
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/recommend", json=request_data)

    assert response.status_code == 422
