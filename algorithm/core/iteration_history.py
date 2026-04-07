import numpy as np
from typing import List, Dict, Any
from pymoo.core.callback import Callback
from pymoo.util.nds.non_dominated_sorting import NonDominatedSorting

from algorithm.evaluation.metrics import calculate_hypervolume

def format_front_points(front: np.ndarray) -> List[Dict[str, float]]:
    """Convert pymoo objective array to readable dicts."""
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

class IterationHistoryCallback(Callback):
    """Pymoo callback to record iteration history during optimization."""

    def __init__(self) -> None:
        super().__init__()
        self.history = []

    def notify(self, algorithm):
        gen = algorithm.n_gen

        # Extract current population's objective matrix
        F = algorithm.pop.get("F")
        if F is None or len(F) == 0:
            return

        # Get Pareto front using non-dominated sorting
        nds = NonDominatedSorting().do(F, only_non_dominated_front=True)
        front = F[nds]

        # Calculate hypervolume using first 2 objectives with reference point [1.2, 1.2]
        # (This matches how ExperimentRunner calculates hypervolume)
        hv = calculate_hypervolume(front[:, :2], np.array([1.2, 1.2])) if len(front) > 0 else 0.0

        # Format the pareto front points
        formatted_front = format_front_points(front)

        # Record history item
        self.history.append({
            "generation": gen,
            "hypervolume": round(float(hv), 4),
            "pareto_front": formatted_front
        })
