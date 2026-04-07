import pytest
from httpx import AsyncClient, ASGITransport
from pathlib import Path
import sys
from unittest.mock import patch
import asyncio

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

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["recorded"]["user_id"] == "test_user"
    assert data["recorded"]["rating"] == 4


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
async def test_run_experiment_async_flow():
    """Test the full async experiment flow including status polling."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Start
        start_res = await client.post("/api/v1/experiments/run", json={"generations": 10, "station_limit": 10})
        assert start_res.status_code == 200
        body = start_res.json()
        assert body["status"] == "started"
        task_id = body["task_id"]

        # Check initial status structure
        status_res = await client.get(f"/api/v1/experiments/status/{task_id}")
        assert status_res.status_code == 200
        status_body = status_res.json()
        assert status_body["task_id"] == task_id
        assert status_body["total_generations"] == 10
        assert "current_algorithm" in status_body
        
        # Wait for completion (it should be fast with limit 10/10)
        max_retries = 10
        for _ in range(max_retries):
            res = await client.get(f"/api/v1/experiments/status/{task_id}")
            data = res.json()
            if data["status"] in ["completed", "error"]:
                break
            await asyncio.sleep(0.5)
            
        final_res = await client.get(f"/api/v1/experiments/status/{task_id}")
        final_data = final_res.json()
        assert final_data["status"] == "completed"
        assert final_data["progress"] == 100.0
        assert final_data["current_algorithm"] == "done"
        assert "algorithms" in final_data["results"]


@pytest.mark.asyncio
async def test_experiment_status_unknown_task():
    """Test 404 for unknown task."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        status_res = await client.get("/api/v1/experiments/status/nonexistent-id")
        assert status_res.status_code == 404


@pytest.mark.asyncio
async def test_run_experiment_invalid_config():
    """Test validation errors for invalid config."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Generations too low
        res1 = await client.post("/api/v1/experiments/run", json={"generations": 5, "station_limit": 10})
        assert res1.status_code == 422
        
        # Invalid time slot
        res2 = await client.post("/api/v1/experiments/run", json={"generations": 10, "station_limit": 10, "time_slot": "invalid"})
        assert res2.status_code == 422


@pytest.mark.asyncio
async def test_run_experiment_error_handling(monkeypatch):
    """Test background task exception updates status to error."""
    # Force an exception in the runner
    def mock_run_comparison(*args, **kwargs):
        raise ValueError("Simulated failure")
        
    from algorithm.experiments.experiment_runner import ExperimentRunner
    monkeypatch.setattr(ExperimentRunner, "run_comparison", mock_run_comparison)
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        start_res = await client.post("/api/v1/experiments/run", json={"generations": 10, "station_limit": 10})
        task_id = start_res.json()["task_id"]
        
        # Wait a moment for background task to execute and fail
        await asyncio.sleep(0.5)
        
        status_res = await client.get(f"/api/v1/experiments/status/{task_id}")
        data = status_res.json()
        assert data["status"] == "error"
        assert "Simulated failure" in data["error_message"]
        assert data["results"] is None
