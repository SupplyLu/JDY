from fastapi import APIRouter, Query, HTTPException
from typing import Dict, Any

from app.models.schemas import RecommendationRequest, RecommendationResponse
from app.services.data_fusion import data_service

# Import algorithms
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[4]))

from algorithm.core.nsga3_optimizer import NSGA3Optimizer
from algorithm.comparison.nearest_first import recommend_nearest
from algorithm.comparison.cheapest_first import recommend_cheapest
from algorithm.comparison.weighted_score import recommend_weighted
from algorithm.core.objectives import evaluate_recommendation

router = APIRouter()


@router.post("/recommend", response_model=RecommendationResponse)
async def get_recommendation(
    request: RecommendationRequest,
    algorithm: str = Query("nsga3", description="Algorithm to use (nsga3, nearest, cheapest, weighted)")
):
    """Get charging station recommendations based on user status and chosen algorithm."""

    stations = data_service.get_all_stations()
    if not stations:
        # For testing empty states
        return RecommendationResponse(
            user_id="user_temp",
            algorithm=algorithm,
            recommendations=[]
        )

    grid = data_service.get_current_grid_status(request.time_preference)
    user_dict = request.model_dump()

    results = []

    if algorithm == "nsga3":
        optimizer = NSGA3Optimizer(n_variables=len(stations), n_objectives=3, pop_size=20, n_generations=10)
        nsga_results = optimizer.optimize(user_dict, stations, grid, request.time_preference)
        # Format for response
        for r in nsga_results[:5]:  # Top 5 Pareto solutions
            # Need to get original station details
            s_detail = data_service.get_station(r["station_id"])
            if s_detail:
                results.append({
                    "station_id": r["station_id"],
                    "name": s_detail["name"],
                    "latitude": s_detail["latitude"],
                    "longitude": s_detail["longitude"],
                    "distance_km": r["metrics"]["distance_km"],
                    "system_cost": r["metrics"]["system_cost"],
                    "user_satisfaction": r["metrics"]["user_satisfaction"],
                    "accessibility_rate": r["metrics"]["accessibility_rate"],
                    "queue_count": s_detail["queue_count"],
                    "available_piles": s_detail["available_piles"],
                    "total_piles": s_detail["total_piles"]
                })
    else:
        # Baseline algorithms
        if algorithm == "nearest":
            candidates = recommend_nearest(user_dict, stations)
        elif algorithm == "cheapest":
            candidates = recommend_cheapest(user_dict, stations, request.time_preference)
        elif algorithm == "weighted":
            candidates = recommend_weighted(user_dict, stations, request.time_preference)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown algorithm: {algorithm}")

        # Evaluate the top 5 candidates to get the metrics
        for s in candidates[:5]:
            eval_res = evaluate_recommendation(user_dict, s, grid, request.time_preference)
            results.append({
                "station_id": s["station_id"],
                "name": s["name"],
                "latitude": s["latitude"],
                "longitude": s["longitude"],
                "distance_km": eval_res["distance_km"],
                "system_cost": eval_res["system_cost"],
                "user_satisfaction": eval_res["user_satisfaction"],
                "accessibility_rate": eval_res["accessibility_rate"],
                "queue_count": s["queue_count"],
                "available_piles": s["available_piles"],
                "total_piles": s["total_piles"]
            })

    return RecommendationResponse(
        user_id="user_temp",
        algorithm=algorithm,
        recommendations=results
    )
