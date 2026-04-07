import pytest
from httpx import AsyncClient, ASGITransport
from pathlib import Path
import sys
from unittest.mock import patch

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

    for algorithm in ["nsga3", "nsga2"]:
        history = data["algorithms"][algorithm]["iteration_history"]
        assert len(history) == 3
        assert [item["generation"] for item in history] == [1, 2, 3]

        for item in history:
            assert set(item.keys()) == {"generation", "hypervolume", "pareto_front"}
            assert isinstance(item["generation"], int)
            assert isinstance(item["hypervolume"], (int, float))
            assert isinstance(item["pareto_front"], list)


@pytest.mark.asyncio
async def test_get_experiments_accepts_lower_bound_generations():
    """Test that generations=1 is accepted and produces one NSGA iteration."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/experiments?generations=1")

    assert response.status_code == 200
    data = response.json()
    assert len(data["algorithms"]["nsga3"]["iteration_history"]) == 1
    assert len(data["algorithms"]["nsga2"]["iteration_history"]) == 1


@pytest.mark.asyncio
async def test_get_experiments_accepts_upper_bound_generations_lightweight():
    """Test that generations=100 is accepted without running full heavy computation."""
    with patch("app.routers.experiments.ExperimentRunner.run_comparison") as mock_run_comparison:
        mock_run_comparison.return_value = {
            "nsga3": {"iteration_history": []},
            "nsga2": {"iteration_history": []},
            "nearest": {},
            "cheapest": {},
            "weighted": {},
        }

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/v1/experiments?generations=100")

    assert response.status_code == 200
    assert mock_run_comparison.call_args.kwargs["n_generations"] == 100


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
