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


@pytest.mark.asyncio
async def test_run_experiment_async():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Start
        start_res = await client.post("/api/v1/experiments/run", json={"generations": 10, "station_limit": 10})
        assert start_res.status_code == 200
        body = start_res.json()
        assert "task_id" in body
        assert body["status"] == "started"
        task_id = body["task_id"]

        # Check status structure
        status_res = await client.get(f"/api/v1/experiments/status/{task_id}")
        assert status_res.status_code == 200
        status_body = status_res.json()
        assert status_body["status"] in ["running", "completed"]
        assert status_body["task_id"] == task_id
        assert "progress" in status_body
        assert "total_generations" in status_body
        assert status_body["total_generations"] == 10


@pytest.mark.asyncio
async def test_experiment_status_unknown_task():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        status_res = await client.get("/api/v1/experiments/status/nonexistent-id")
        assert status_res.status_code == 404
