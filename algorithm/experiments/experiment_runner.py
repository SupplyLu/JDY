import json
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

from algorithm.comparison.nearest_first import recommend_nearest
from algorithm.comparison.cheapest_first import recommend_cheapest
from algorithm.comparison.weighted_score import recommend_weighted
from algorithm.core.nsga3_optimizer import NSGA3Optimizer
from algorithm.core.nsga2_optimizer import NSGA2Optimizer
from algorithm.core.objectives import evaluate_recommendation
from algorithm.evaluation.metrics import calculate_hypervolume


class ExperimentRunner:
    """Run comparison experiments between NSGA-III and baseline algorithms."""

    def __init__(self, stations: List[Dict[str, Any]], users: List[Dict[str, Any]],
                 grid: Dict[str, Any], time_slot: str = "peak"):
        self.stations = stations
        self.users = users
        self.grid = grid
        self.time_slot = time_slot

    def _format_pareto_front(self, front: np.ndarray) -> List[Dict[str, float]]:
        if len(front) == 0:
            return []

        return [
            {
                "system_cost": round(float(point[0]), 2),
                "user_satisfaction": round(float(1 - point[1]), 3),
                "accessibility_rate": round(float(1 - point[2]), 3)
            }
            for point in front
        ]

    def run_comparison(self, n_generations: int = 10, algorithms: List[str] = None, progress_callback=None) -> Dict[str, Any]:
        """Execute all algorithms and compute comparison metrics."""
        results = {}

        # Run NSGA-III on first user (for simplicity)
        user = self.users[0]
        nsga3_optimizer = NSGA3Optimizer(
            n_variables=len(self.stations),
            n_objectives=3,
            pop_size=10,
            n_generations=n_generations
        )

        def nsga3_cb(gen):
            if progress_callback:
                progress_callback("nsga3", gen, n_generations)

        nsga3_solutions = nsga3_optimizer.optimize(
            user,
            self.stations,
            self.grid,
            self.time_slot,
            progress_callback=nsga3_cb
        )
        nsga3_front = np.array([s["objectives"] for s in nsga3_solutions])

        results["nsga3"] = {
            "solutions": nsga3_solutions,
            "pareto_front": self._format_pareto_front(nsga3_front),
            "metrics": self._calculate_algorithm_metrics(nsga3_solutions, nsga3_front)
        }

        # Run NSGA-II on first user
        nsga2_optimizer = NSGA2Optimizer(
            n_variables=len(self.stations),
            n_objectives=3,
            pop_size=10,
            n_generations=n_generations
        )

        def nsga2_cb(gen):
            if progress_callback:
                progress_callback("nsga2", gen, n_generations)

        nsga2_solutions = nsga2_optimizer.optimize(
            user,
            self.stations,
            self.grid,
            self.time_slot,
            progress_callback=nsga2_cb
        )
        nsga2_front = np.array([s["objectives"] for s in nsga2_solutions])

        results["nsga2"] = {
            "solutions": nsga2_solutions,
            "pareto_front": self._format_pareto_front(nsga2_front),
            "metrics": self._calculate_algorithm_metrics(nsga2_solutions, nsga2_front)
        }

        # Run nearest first
        nearest_recs = recommend_nearest(user, self.stations)
        nearest_eval = [evaluate_recommendation(user, rec, self.grid, self.time_slot) for rec in nearest_recs[:3]]
        nearest_front = np.array([[e["system_cost"], 1 - e["user_satisfaction"], 1 - e["accessibility_rate"]]
                                  for e in nearest_eval])
        results["nearest"] = {
            "recommendations": nearest_recs[:3],
            "metrics": self._calculate_algorithm_metrics(nearest_eval, nearest_front)
        }

        # Run cheapest first
        cheapest_recs = recommend_cheapest(user, self.stations, self.time_slot)
        cheapest_eval = [evaluate_recommendation(user, rec, self.grid, self.time_slot) for rec in cheapest_recs[:3]]
        cheapest_front = np.array([[e["system_cost"], 1 - e["user_satisfaction"], 1 - e["accessibility_rate"]]
                                   for e in cheapest_eval])
        results["cheapest"] = {
            "recommendations": cheapest_recs[:3],
            "metrics": self._calculate_algorithm_metrics(cheapest_eval, cheapest_front)
        }

        # Run weighted score
        weighted_recs = recommend_weighted(user, self.stations, self.time_slot)
        weighted_eval = [evaluate_recommendation(user, rec, self.grid, self.time_slot) for rec in weighted_recs[:3]]
        weighted_front = np.array([[e["system_cost"], 1 - e["user_satisfaction"], 1 - e["accessibility_rate"]]
                                   for e in weighted_eval])
        results["weighted"] = {
            "recommendations": weighted_recs[:3],
            "metrics": self._calculate_algorithm_metrics(weighted_eval, weighted_front)
        }

        return results

    def _calculate_algorithm_metrics(self, solutions, front: np.ndarray) -> Dict[str, float]:
        """Calculate common metrics for an algorithm."""
        if len(solutions) == 0:
            return {"hv_mean": 0.0, "avg_cost": 0.0, "avg_satisfaction": 0.0, "avg_accessibility": 0.0}

        # For 3D hypervolume, use a simple reference point (1.2, 1.2, 1.2) in normalized space
        # But our calculate_hypervolume only handles 2D, so use first 2 objectives for now
        hv = calculate_hypervolume(front[:, :2], np.array([1.2, 1.2])) if len(front) > 0 else 0.0

        # Solutions may be dicts with direct metrics or evaluation results
        if "metrics" in solutions[0]:
            avg_cost = np.mean([s["metrics"]["system_cost"] for s in solutions])
            avg_sat = np.mean([s["metrics"]["user_satisfaction"] for s in solutions])
            avg_acc = np.mean([s["metrics"]["accessibility_rate"] for s in solutions])
        else:
            avg_cost = np.mean([s["system_cost"] for s in solutions])
            avg_sat = np.mean([s["user_satisfaction"] for s in solutions])
            avg_acc = np.mean([s["accessibility_rate"] for s in solutions])

        return {
            "hv_mean": round(float(hv), 4),
            "avg_cost": round(float(avg_cost), 2),
            "avg_satisfaction": round(float(avg_sat), 3),
            "avg_accessibility": round(float(avg_acc), 3)
        }

    def save_report(self, results: Dict[str, Any], output_path: Path) -> None:
        """Save experiment results to JSON report."""
        report = {
            "timestamp": "2026-04-04",
            "algorithms": results,
            "summary": {
                "best_hv_mean": max((alg_data["metrics"]["hv_mean"] for alg_data in results.values()), default=0.0)
            }
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
