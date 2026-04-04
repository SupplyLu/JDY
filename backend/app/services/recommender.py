from typing import Dict, Any, List
from fastapi import HTTPException

# Import algorithms
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[4]))

from algorithm.core.nsga3_optimizer import NSGA3Optimizer
from algorithm.core.nsga2_optimizer import NSGA2Optimizer
# Assuming we will have NSGA2 soon, add the placeholder logic or import later
from algorithm.comparison.nearest_first import recommend_nearest
from algorithm.comparison.cheapest_first import recommend_cheapest
from algorithm.comparison.weighted_score import recommend_weighted
from algorithm.core.objectives import evaluate_recommendation


class RecommenderService:
    """Service to handle recommendation logic and interact with algorithms."""

    def get_recommendations(
        self,
        user_dict: Dict[str, Any],
        stations: List[Dict[str, Any]],
        grid: Dict[str, Any],
        algorithm: str,
        time_preference: str,
        data_service: Any
    ) -> List[Dict[str, Any]]:
        results = []

        if algorithm == "nsga3":
            optimizer = NSGA3Optimizer(n_variables=len(stations), n_objectives=3, pop_size=20, n_generations=10)
            nsga_results = optimizer.optimize(user_dict, stations, grid, time_preference)
            # Format for response
            for r in nsga_results[:5]:  # Top 5 Pareto solutions
                s_detail = data_service.get_station(r["station_id"])
                if s_detail:
                    results.append(self._format_result(s_detail, r["metrics"]))
        elif algorithm == "nsga2":
            optimizer = NSGA2Optimizer(n_variables=len(stations), n_objectives=3, pop_size=20, n_generations=10)
            nsga_results = optimizer.optimize(user_dict, stations, grid, time_preference)
            for r in nsga_results[:5]:
                s_detail = data_service.get_station(r["station_id"])
                if s_detail:
                    results.append(self._format_result(s_detail, r["metrics"]))
        else:
            # Baseline algorithms
            if algorithm == "nearest":
                candidates = recommend_nearest(user_dict, stations)
            elif algorithm == "cheapest":
                candidates = recommend_cheapest(user_dict, stations, time_preference)
            elif algorithm == "weighted":
                candidates = recommend_weighted(user_dict, stations, time_preference)
            else:
                raise HTTPException(status_code=400, detail=f"Unknown algorithm: {algorithm}")

            # Evaluate the top 5 candidates to get the metrics
            for s in candidates[:5]:
                eval_res = evaluate_recommendation(user_dict, s, grid, time_preference)
                results.append(self._format_result(s, eval_res))

        return results

    def _format_result(self, station: Dict[str, Any], metrics: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "station_id": station["station_id"],
            "name": station["name"],
            "latitude": station["latitude"],
            "longitude": station["longitude"],
            "distance_km": metrics["distance_km"],
            "system_cost": metrics["system_cost"],
            "user_satisfaction": metrics["user_satisfaction"],
            "accessibility_rate": metrics["accessibility_rate"],
            "queue_count": station["queue_count"],
            "available_piles": station["available_piles"],
            "total_piles": station["total_piles"]
        }


recommender_service = RecommenderService()