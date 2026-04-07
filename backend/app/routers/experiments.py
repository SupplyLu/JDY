from fastapi import APIRouter, Query, BackgroundTasks, HTTPException
from typing import Dict, Any
import uuid

from ..services.data_fusion import data_service
from ..models.schemas import FeedbackRequest, ExperimentConfig

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[4]))

from algorithm.experiments.experiment_runner import ExperimentRunner

router = APIRouter()

# In-memory task store
running_tasks: Dict[str, dict] = {}


def run_experiment_task(task_id: str, config: ExperimentConfig):
    try:
        stations = data_service.get_all_stations()[:config.station_limit]
        users = data_service.vehicles[:1] if data_service.vehicles else [{"origin_latitude": 39.9, "origin_longitude": 116.4, "battery_level": 30, "expected_charge_ratio": 0.5}]
        grid = data_service.get_current_grid_status()

        def progress_cb(alg_name, current_gen, total_gen):
            # Calculate overall progress. Assume nsga3 is 0-50%, nsga2 is 50-100%
            base = 0
            if alg_name == "nsga2":
                base = 50

            # Simple assumption: 2 algorithms take 50% each
            alg_progress = (current_gen / total_gen) * 50
            running_tasks[task_id]["progress"] = round(base + alg_progress, 1)
            running_tasks[task_id]["current_generation"] = current_gen

        runner = ExperimentRunner(stations, users, grid, config.time_slot)
        results = runner.run_comparison(n_generations=config.generations, progress_callback=progress_cb)

        running_tasks[task_id]["status"] = "completed"
        running_tasks[task_id]["progress"] = 100.0
        running_tasks[task_id]["results"] = {"algorithms": results}

    except Exception as e:
        running_tasks[task_id]["status"] = "error"
        running_tasks[task_id]["error_message"] = str(e)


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


@router.post("/experiments/run")
async def start_experiment(config: ExperimentConfig, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    running_tasks[task_id] = {
        "task_id": task_id,
        "status": "running",
        "progress": 0.0,
        "current_generation": 0,
        "total_generations": config.generations,
        "results": None
    }
    background_tasks.add_task(run_experiment_task, task_id, config)
    return {"task_id": task_id, "status": "started"}


@router.get("/experiments/status/{task_id}")
async def get_experiment_status(task_id: str):
    if task_id not in running_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return running_tasks[task_id]
