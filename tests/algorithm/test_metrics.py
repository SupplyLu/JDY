from pathlib import Path
import sys
import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[2]))

from algorithm.evaluation.metrics import (
    calculate_hypervolume,
    calculate_gd,
    calculate_igd,
    normalize_objectives
)


def test_calculate_hypervolume_computes_volume_under_reference_point():
    """Test hypervolume calculation."""
    # Two simple 2D points: (0.2, 0.8) and (0.8, 0.2)
    # Ref point at (1.0, 1.0)
    # Area(p1) = (1-0.2)*(1-0.8) = 0.16
    # Area(p2) = (1-0.8)*(1-0.2) = 0.16
    # Intersection = (1-0.8)*(1-0.8) = 0.04
    # Total area = 0.16 + 0.16 - 0.04 = 0.28
    front = np.array([
        [0.2, 0.8],
        [0.8, 0.2]
    ])
    ref_point = np.array([1.0, 1.0])

    hv = calculate_hypervolume(front, ref_point)

    assert isinstance(hv, float)
    assert hv > 0
    assert abs(hv - 0.28) < 0.01


def test_calculate_gd_computes_distance_from_found_to_true():
    """Test Generational Distance."""
    # True front: points on origin
    true_front = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0]])
    # Found front: shifted by 0.5 in both dimensions
    found_front = np.array([[0.5, 0.5]])

    gd = calculate_gd(found_front, true_front)

    assert isinstance(gd, float)
    # Distance from (0.5, 0.5) to nearest true point (0.0, 0.0) is sqrt(0.5) = 0.707
    assert abs(gd - 0.707) < 0.01


def test_calculate_igd_computes_distance_from_true_to_found():
    """Test Inverted Generational Distance."""
    true_front = np.array([[0.0, 0.0]])
    found_front = np.array([[0.5, 0.5], [1.0, 1.0]])

    igd = calculate_igd(found_front, true_front)

    assert isinstance(igd, float)
    # Distance from true point (0.0, 0.0) to nearest found point (0.5, 0.5)
    assert abs(igd - 0.707) < 0.01


def test_normalize_objectives_scales_to_unit_range():
    """Test objective normalization."""
    fronts = [
        np.array([[10.0, 100.0], [20.0, 50.0]]),  # Algorithm 1
        np.array([[15.0, 75.0], [30.0, 25.0]])    # Algorithm 2
    ]

    normalized = normalize_objectives(fronts)

    assert len(normalized) == 2
    # Combined min = [10.0, 25.0]
    # Combined max = [30.0, 100.0]
    # First point of first alg: (10-10)/(30-10) = 0.0, (100-25)/(100-25) = 1.0
    assert np.allclose(normalized[0][0], [0.0, 1.0])
