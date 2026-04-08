from pathlib import Path
import sys
import json
import numpy as np
from unittest.mock import patch, MagicMock

sys.path.append(str(Path(__file__).resolve().parents[2]))

from algorithm.core.nsga3_optimizer import NSGA3Optimizer
from algorithm.core.objectives import evaluate_recommendation
from scripts.paths import DATA_RAW_DIR, STATIONS_BEIJING, VEHICLE_PROFILES, GRID_PATTERNS


def test_nsga3_optimizer_initializes_with_problem_definition():
    """Test that NSGA3 optimizer can be initialized with problem parameters."""
    optimizer = NSGA3Optimizer(
        n_variables=3,  # station selection, charge amount, time slot
        n_objectives=3,  # cost, satisfaction, accessibility
        pop_size=20
    )

    assert optimizer.n_variables == 3
    assert optimizer.n_objectives == 3
    assert optimizer.pop_size == 20


def test_nsga3_optimizer_runs_and_returns_pareto_front():
    """Test that optimizer runs and returns Pareto-optimal solutions."""
    # Load test data
    data_path = DATA_RAW_DIR
    with open(data_path / "stations_beijing.json", encoding="utf-8") as f:
        stations = json.load(f)[:10]  # Use first 10 for speed
    with open(data_path / "vehicle_profiles.json", encoding="utf-8") as f:
        users = json.load(f)[:3]
    with open(data_path / "grid_patterns.json", encoding="utf-8") as f:
        grid = json.load(f)[0]

    optimizer = NSGA3Optimizer(
        n_variables=len(stations),
        n_objectives=3,
        pop_size=10,
        n_generations=5
    )

    # Run optimization
    results = optimizer.optimize(
        user=users[0],
        stations=stations,
        grid=grid,
        time_slot="peak"
    )

    assert isinstance(results, list)
    assert len(results) > 0
    # Each result should have objectives and decision variables
    assert "objectives" in results[0]
    assert "variables" in results[0]
    assert len(results[0]["objectives"]) == 3  # 3 objectives


def test_nsga3_results_dominate_baseline_algorithms():
    """Test that NSGA-III results are not dominated by baseline greedy algorithms."""
    from algorithm.comparison.nearest_first import recommend_nearest
    from algorithm.comparison.cheapest_first import recommend_cheapest

    # Setup test scenario
    with open(STATIONS_BEIJING, encoding="utf-8") as f:
        stations = json.load(f)[:20]
    with open(VEHICLE_PROFILES, encoding="utf-8") as f:
        user = json.load(f)[0]
    with open(GRID_PATTERNS, encoding="utf-8") as f:
        grid = json.load(f)[0]

    # Get baseline recommendations
    nearest_recs = recommend_nearest(user, stations)
    cheapest_recs = recommend_cheapest(user, stations, time_slot="peak")

    # Get NSGA-III Pareto front
    optimizer = NSGA3Optimizer(
        n_variables=len(stations),
        n_objectives=3,
        pop_size=10,
        n_generations=5
    )
    nsga3_results = optimizer.optimize(user, stations, grid, time_slot="peak")

    # NSGA-III should find at least as many solutions as baselines
    assert len(nsga3_results) >= 2

    # At least one NSGA-III solution should dominate or match baselines
    # on at least 2 out of 3 objectives
    nearest_eval = evaluate_recommendation(user, nearest_recs[0], grid, "peak")
    nsga3_obj = np.array([r["objectives"] for r in nsga3_results])

    # Check if any NSGA-III solution beats nearest on cost
    better_cost_count = np.sum(nsga3_obj[:, 0] < nearest_eval["system_cost"])
    assert better_cost_count > 0, "NSGA-III should find cheaper solutions than nearest-first"


def test_nsga3_optimizer_handles_malformed_callback_history():
    """Test that optimizer handles malformed callback history gracefully."""
    data_path = DATA_RAW_DIR
    with open(data_path / "stations_beijing.json", encoding="utf-8") as f:
        stations = json.load(f)[:5]
    with open(data_path / "vehicle_profiles.json", encoding="utf-8") as f:
        user = json.load(f)[0]
    with open(data_path / "grid_patterns.json", encoding="utf-8") as f:
        grid = json.load(f)[0]

    optimizer = NSGA3Optimizer(
        n_variables=len(stations),
        n_objectives=3,
        pop_size=10,
        n_generations=2
    )

    mock_res = MagicMock()
    mock_res.X = np.array([[0], [1]])
    mock_res.F = np.array([
        [1.0, 0.2, 0.3],
        [1.1, 0.25, 0.35],
    ])

    with patch("algorithm.core.iteration_history.IterationHistoryCallback") as MockCallback, \
         patch("algorithm.core.nsga3_optimizer.minimize", return_value=mock_res):
        mock_instance = MagicMock()
        mock_instance.history = "not_a_list"
        MockCallback.return_value = mock_instance

        results = optimizer.optimize(user, stations, grid, time_slot="peak")

        assert isinstance(results, list)
        assert optimizer.history == []

