from fastapi import APIRouter, Query, BackgroundTasks, HTTPException
from typing import Dict, Any
import uuid
import time

from ..services.data_fusion import data_service
from ..models.schemas import FeedbackRequest, ExperimentConfig

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[4]))

from algorithm.experiments.experiment_runner import ExperimentRunner

router = APIRouter()

# In-memory task store (task_id -> dict)
# Keys: task_id, status, progress, current_generation, total_generations, 
#       current_algorithm, results, error_message, updated_at
running_tasks: Dict[str, dict] = {}

def cleanup_stale_tasks():
    """Remove completed/error tasks older than 1 hour to prevent memory leaks."""
    now = time.time()
    stale_keys = [
        k for k, v in running_tasks.items()
        if v.get("status") in {"completed", "error"}
        and now - v.get("updated_at", now) > 3600
    ]
    for k in stale_keys:
        del running_tasks[k]

def run_experiment_task(task_id: str, config: ExperimentConfig):
    try:
        stations = data_service.get_all_stations()[:config.station_limit]
        users = data_service.vehicles[:1] if data_service.vehicles else [{"origin_latitude": 39.9, "origin_longitude": 116.4, "battery_level": 30, "expected_charge_ratio": 0.5}]
        grid = data_service.get_current_grid_status()

        def progress_cb(alg_name, current_gen, total_gen):
            # Calculate overall progress. 
            # nsga3: 0-45%, nsga2: 45-90%, baselines: 90-100%
            base = 0
            if alg_name == "nsga2":
                base = 45

            alg_progress = (current_gen / total_gen) * 45
            
            # Update state
            task = running_tasks.get(task_id)
            if task:
                task["progress"] = round(base + alg_progress, 1)
                task["current_generation"] = current_gen
                task["current_algorithm"] = alg_name
                task["updated_at"] = time.time()

        runner = ExperimentRunner(stations, users, grid, config.time_slot)
        
        # The runner executes nsga3, nsga2, and 3 baselines sequentially
        results = runner.run_comparison(n_generations=config.generations, progress_callback=progress_cb)

        # Mark as 100% when fully complete
        task = running_tasks.get(task_id)
        if task:
            task["status"] = "completed"
            task["progress"] = 100.0
            task["current_algorithm"] = "done"
            task["results"] = {"algorithms": results}
            task["updated_at"] = time.time()

    except Exception as e:
        task = running_tasks.get(task_id)
        if task:
            task["status"] = "error"
            task["error_message"] = str(e)
            task["updated_at"] = time.time()


@router.get("/experiments")
async def run_experiments(
    limit: int = Query(50, description="Limit number of stations to speed up testing"),
    generations: int = Query(5, ge=1, le=100, description="Number of generations for NSGA experiments"),
):
    """Run baseline vs NSGA comparison experiments with configurable generations."""
    stations = data_service.get_all_stations()[:limit]
    users = data_service.vehicles[:1] if data_service.vehicles else [{"origin_latitude": 39.9, "origin_longitude": 116.4, "battery_level": 30, "expected_charge_ratio": 0.5}]
    grid = data_service.get_current_grid_status()

    if not stations:
        return {"algorithms": {"nsga3": {}, "nsga2": {}, "nearest": {}, "cheapest": {}, "weighted": {}}}

    runner = ExperimentRunner(stations, users, grid, "peak")
    # Generation count is configurable via query parameter (1-100).
    results = runner.run_comparison(n_generations=generations)

    return {"algorithms": results}


@router.post("/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    """Record user feedback for a recommendation (mock implementation)."""
    # In a real system, this would write to a database
    return {"status": "success", "recorded": feedback.model_dump()}


@router.post("/experiments/run")
async def start_experiment(config: ExperimentConfig, background_tasks: BackgroundTasks):
    # Occasional cleanup
    if len(running_tasks) % 10 == 0:
        cleanup_stale_tasks()
        
    task_id = str(uuid.uuid4())
    running_tasks[task_id] = {
        "task_id": task_id,
        "status": "running",
        "progress": 0.0,
        "current_generation": 0,
        "total_generations": config.generations,
        "current_algorithm": "initializing",
        "results": None,
        "updated_at": time.time()
    }
    background_tasks.add_task(run_experiment_task, task_id, config)
    return {"task_id": task_id, "status": "started"}


@router.get("/experiments/status/{task_id}")
async def get_experiment_status(task_id: str):
    if task_id not in running_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return running_tasks[task_id]
