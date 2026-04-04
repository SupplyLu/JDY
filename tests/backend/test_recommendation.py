import pytest
from httpx import AsyncClient, ASGITransport
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[2] / "backend"))

from app.main import app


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
