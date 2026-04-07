from fastapi import APIRouter, Query
from typing import Dict, Any

from ..services.data_fusion import data_service
from ..models.schemas import FeedbackRequest, ExperimentConfig

import uuid
from fastapi import BackgroundTasks, HTTPException

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[4]))

from algorithm.experiments.experiment_runner import ExperimentRunner

router = APIRouter()

# In-memory task store
running_tasks: Dict[str, dict] = {}


@router.get("/experiments")
async def run_experiments(limit: int = Query(50, description="Limit number of stations to speed up testing")):
    """Run baseline vs NSGA-III comparison experiments and return results."""
    stations = data_service.get_all_stations()[:limit]
    users = data_service.vehicles[:1] if data_service.vehicles else [{"origin_latitude": 39.9, "origin_longitude": 116.4, "battery_level": 30, "expected_charge_ratio": 0.5}]
    grid = data_service.get_current_grid_status()

    if not stations:
        return {"algorithms": {"nsga3": {}, "nsga2": {}, "nearest": {}, "cheapest": {}, "weighted": {}}}

    runner = ExperimentRunner(stations, users, grid, "peak")
    # For API response, run fewer generations so it doesn't time out
    results = runner.run_comparison(n_generations=5)

    return {"algorithms": results}


@router.post("/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    """Record user feedback for a recommendation (mock implementation)."""
    # In a real system, this would write to a database
    return {"status": "success", "recorded": feedback.model_dump()}
