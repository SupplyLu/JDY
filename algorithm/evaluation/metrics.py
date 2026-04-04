import numpy as np
from typing import List


def calculate_hypervolume(front: np.ndarray, ref_point: np.ndarray) -> float:
    """Calculate 2D hypervolume for minimization problems."""
    if len(front) == 0:
        return 0.0

    # Sort by first objective ascending
    sorted_front = front[np.argsort(front[:, 0])]

    hv = 0.0
    prev_f2 = ref_point[1]

    for point in sorted_front:
        width = ref_point[0] - point[0]
        height = prev_f2 - point[1]
        if width > 0 and height > 0:
            hv += width * height
        prev_f2 = point[1]

    return float(hv)


def calculate_gd(found_front: np.ndarray, true_front: np.ndarray) -> float:
    """Calculate Generational Distance."""
    if len(found_front) == 0 or len(true_front) == 0:
        return float('inf')

    distances = []
    for found_point in found_front:
        min_dist = np.min(np.linalg.norm(true_front - found_point, axis=1))
        distances.append(min_dist)

    return float(np.mean(distances))


def calculate_igd(found_front: np.ndarray, true_front: np.ndarray) -> float:
    """Calculate Inverted Generational Distance."""
    if len(found_front) == 0 or len(true_front) == 0:
        return float('inf')

    distances = []
    for true_point in true_front:
        min_dist = np.min(np.linalg.norm(found_front - true_point, axis=1))
        distances.append(min_dist)

    return float(np.mean(distances))


def normalize_objectives(fronts: List[np.ndarray]) -> List[np.ndarray]:
    """Normalize multiple Pareto fronts to [0, 1] range jointly."""
    if not fronts:
        return []

    # Combine all fronts to find global min/max
    combined = np.vstack(fronts)
    global_min = np.min(combined, axis=0)
    global_max = np.max(combined, axis=0)

    normalized_fronts = []
    for front in fronts:
        # Avoid division by zero
        ranges = global_max - global_min
        ranges[ranges == 0] = 1.0
        normalized = (front - global_min) / ranges
        normalized_fronts.append(normalized)

    return normalized_fronts
