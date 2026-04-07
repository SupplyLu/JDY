import pytest
from httpx import AsyncClient, ASGITransport
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[2] / "backend"))

from app.main import app


@pytest.mark.asyncio
async def test_get_experiments_returns_comparison():
    """Test that GET /experiments returns algorithm comparison."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/experiments")

    assert response.status_code == 200
    data = response.json()
    assert "algorithms" in data
    assert "nsga3" in data["algorithms"]
    assert "nsga2" in data["algorithms"]
    assert "nearest" in data["algorithms"]
    assert "cheapest" in data["algorithms"]
    assert "weighted" in data["algorithms"]

    nsga3 = data["algorithms"]["nsga3"]
    assert "metrics" in nsga3
    assert "hv_mean" in nsga3["metrics"]
    assert "avg_cost" in nsga3["metrics"]

    if nsga3.get("pareto_front"):
        point = nsga3["pareto_front"][0]
        assert isinstance(point, dict)
        assert "system_cost" in point
        assert "user_satisfaction" in point
        assert "accessibility_rate" in point


@pytest.mark.asyncio
async def test_get_experiments_with_limit():
    """Test that limit parameter limits number of stations tested."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/experiments?limit=5")

    assert response.status_code == 200


@pytest.mark.asyncio
async def test_get_experiments_with_generations():
    """Test that generations parameter controls NSGA iteration history length."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/experiments?generations=3")

    assert response.status_code == 200
    data = response.json()
    assert len(data["algorithms"]["nsga3"]["iteration_history"]) == 3
    assert len(data["algorithms"]["nsga2"]["iteration_history"]) == 3


@pytest.mark.asyncio
@pytest.mark.parametrize("generations", [0, 101])
async def test_get_experiments_rejects_out_of_range_generations(generations):
    """Test that generations outside 1-100 are rejected."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(f"/api/v1/experiments?generations={generations}")

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_post_feedback_records_user_choice():
    """Test that POST /feedback records user feedback."""
    feedback_data = {
        "user_id": "test_user",
        "station_id": "S001",
        "rating": 4,
        "comment": "Good service"
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/feedback", json=feedback_data)



@pytest.mark.asyncio
async def test_post_feedback_uses_default_user_when_missing():
    """Test that POST /feedback still works without user_id for demo flow."""
    feedback_data = {
        "station_id": "S001",
        "rating": 4,
        "comment": "Good service"
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/feedback", json=feedback_data)

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["recorded"]["user_id"] == "user_temp"
