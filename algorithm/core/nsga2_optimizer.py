import numpy as np
from typing import Any, Dict, List
from pymoo.core.problem import Problem
from pymoo.core.callback import Callback
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize
from pymoo.termination.default import DefaultMultiObjectiveTermination

from algorithm.core.objectives import evaluate_recommendation


class ChargingStationProblem2(Problem):
    """
    Define the multiobjective problem for pymoo NSGA-II.
    Variables: 1 integer variable (index of selected station)
    Objectives: 3 (Cost, -Satisfaction, -Accessibility) - minimize all
    """
    def __init__(self, user: Dict[str, Any], stations: List[Dict[str, Any]], grid: Dict[str, Any], time_slot: str):
        super().__init__(
            n_var=1,
            n_obj=3,
            n_ieq_constr=0,
            xl=np.array([0]),
            xu=np.array([len(stations) - 1]),
            vtype=int
        )
        self.user = user
        self.stations = stations
        self.grid = grid
        self.time_slot = time_slot

    def _evaluate(self, x, out, *args, **kwargs):
        pop_size = x.shape[0]
        f = np.zeros((pop_size, self.n_obj))

        for i in range(pop_size):
            station_idx = int(round(x[i, 0]))
            station_idx = max(0, min(station_idx, len(self.stations) - 1))

            station = self.stations[station_idx]
            eval_result = evaluate_recommendation(
                self.user, station, self.grid, self.time_slot
            )

            f[i, 0] = eval_result["system_cost"]
            f[i, 1] = 1.0 - eval_result["user_satisfaction"]
            f[i, 2] = 1.0 - eval_result["accessibility_rate"]

        out["F"] = f


class NSGA2Optimizer:
    """NSGA-II Optimizer wrapper using pymoo for charging station recommendation."""

    def __init__(
        self,
        n_variables: int,
        n_objectives: int = 3,
        pop_size: int = 20,
        n_generations: int = 50,
    ) -> None:
        self.n_variables = n_variables
        self.n_objectives = n_objectives
        self.pop_size = pop_size
        self.n_generations = n_generations
        self.history = []

    def optimize(
        self,
        user: Dict[str, Any],
        stations: List[Dict[str, Any]],
        grid: Dict[str, Any],
        time_slot: str = "peak",
        progress_callback=None
    ) -> List[Dict[str, Any]]:
        """Run NSGA-II to find Pareto-optimal station recommendations."""
        self.history = []

        if not stations:
            return []

        problem = ChargingStationProblem2(user, stations, grid, time_slot)

        # Initialize NSGA-II algorithm
        algorithm = NSGA2(
            pop_size=self.pop_size
        )

        # Define termination criterion
        termination = DefaultMultiObjectiveTermination(
            xtol=1e-8,
            cvtol=1e-6,
            ftol=0.0025,
            period=30,
            n_max_gen=self.n_generations,
            n_max_evals=100000
        )

        from algorithm.core.iteration_history import IterationHistoryCallback

        class CombinedCallback(IterationHistoryCallback):
            def __init__(self, external_cb) -> None:
                super().__init__()
                self.external_cb = external_cb

            def notify(self, algorithm):
                super().notify(algorithm)
                if self.external_cb:
                    self.external_cb(algorithm.n_gen)

        callback = CombinedCallback(progress_callback) if progress_callback else IterationHistoryCallback()


        # Execute optimization
        kwargs = dict(
            problem=problem,
            algorithm=algorithm,
            termination=termination,
            seed=1,
            callback=callback,
            save_history=False,
            verbose=False,
        )
        res = minimize(**kwargs)

        if hasattr(callback, 'history') and isinstance(callback.history, list):
            self.history = callback.history

        # Process results
        candidates = []
        seen_indices = set()

        if res.X is None:
            return self._fallback_recommendation(user, stations, grid, time_slot)

        X_array = res.X if len(res.X.shape) > 1 else res.X.reshape(-1, 1)
        F_array = res.F if len(res.F.shape) > 1 else res.F.reshape(-1, self.n_objectives)

        for i in range(len(X_array)):
            station_idx = int(round(X_array[i, 0]))
            station_idx = max(0, min(station_idx, len(stations) - 1))

            if station_idx in seen_indices:
                continue
            seen_indices.add(station_idx)

            station = stations[station_idx]
            eval_result = evaluate_recommendation(user, station, grid, time_slot)

            candidates.append({
                "station_id": station["station_id"],
                "variables": {
                    "station_index": station_idx,
                    "expected_charge_ratio": user.get("expected_charge_ratio", 0.5),
                },
                "objectives": F_array[i].tolist(),
                "metrics": {
                    "system_cost": eval_result["system_cost"],
                    "user_satisfaction": eval_result["user_satisfaction"],
                    "accessibility_rate": eval_result["accessibility_rate"],
                    "distance_km": eval_result["distance_km"],
                },
            })

        if len(candidates) < 3:
            candidates = self._ensure_solution_diversity(candidates, user, stations, grid, time_slot)

        candidates.sort(key=lambda x: x["metrics"]["system_cost"])
        return candidates

    def _fallback_recommendation(self, user, stations, grid, time_slot):
        """Fallback if optimization fails."""
        eval_results = evaluate_recommendation(user, stations, grid, time_slot)
        eval_results.sort(key=lambda x: x["system_cost"])

        candidates = []
        for idx, station in enumerate(eval_results[:5]):
            original_idx = stations.index(next(s for s in stations if s["station_id"] == station["station_id"]))
            candidates.append({
                "station_id": station["station_id"],
                "variables": {
                    "station_index": original_idx,
                    "expected_charge_ratio": user.get("expected_charge_ratio", 0.5),
                },
                "objectives": [
                    station["system_cost"],
                    1.0 - station["user_satisfaction"],
                    1.0 - station["accessibility_rate"]
                ],
                "metrics": {
                    "system_cost": station["system_cost"],
                    "user_satisfaction": station["user_satisfaction"],
                    "accessibility_rate": station["accessibility_rate"],
                    "distance_km": station["distance_km"],
                },
            })
        return candidates

    def _ensure_solution_diversity(self, candidates, user, stations, grid, time_slot):
        """Pad solutions to ensure we have enough options."""
        eval_results = evaluate_recommendation(user, stations, grid, time_slot)
        seen_ids = {c["station_id"] for c in candidates}

        by_cost = sorted(eval_results, key=lambda x: x["system_cost"])
        for station in by_cost:
            if station["station_id"] not in seen_ids:
                original_idx = stations.index(next(s for s in stations if s["station_id"] == station["station_id"]))
                candidates.append({
                    "station_id": station["station_id"],
                    "variables": {"station_index": original_idx},
                    "objectives": [station["system_cost"], 1.0 - station["user_satisfaction"], 1.0 - station["accessibility_rate"]],
                    "metrics": {
                        "system_cost": station["system_cost"],
                        "user_satisfaction": station["user_satisfaction"],
                        "accessibility_rate": station["accessibility_rate"],
                        "distance_km": station["distance_km"],
                    },
                })
                seen_ids.add(station["station_id"])
                break

        by_sat = sorted(eval_results, key=lambda x: x["user_satisfaction"], reverse=True)
        for station in by_sat:
            if station["station_id"] not in seen_ids:
                original_idx = stations.index(next(s for s in stations if s["station_id"] == station["station_id"]))
                candidates.append({
                    "station_id": station["station_id"],
                    "variables": {"station_index": original_idx},
                    "objectives": [station["system_cost"], 1.0 - station["user_satisfaction"], 1.0 - station["accessibility_rate"]],
                    "metrics": {
                        "system_cost": station["system_cost"],
                        "user_satisfaction": station["user_satisfaction"],
                        "accessibility_rate": station["accessibility_rate"],
                        "distance_km": station["distance_km"],
                    },
                })
                seen_ids.add(station["station_id"])
                break

        return candidates
