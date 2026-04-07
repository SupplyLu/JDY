from pathlib import Path
import sys
import json
from unittest.mock import patch, MagicMock
import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[2]))

from algorithm.core.nsga2_optimizer import NSGA2Optimizer


def test_nsga2_optimizer_initializes_with_parameters():
    optimizer = NSGA2Optimizer(n_variables=5, n_objectives=3, pop_size=20, n_generations=10)
    assert optimizer.n_variables == 5
    assert optimizer.n_objectives == 3
    assert optimizer.pop_size == 20
    assert optimizer.n_generations == 10


def test_nsga2_optimizer_returns_solution_list():
    with open("data/raw/stations_beijing.json", encoding="utf-8") as f:
        stations = json.load(f)[:10]
    with open("data/raw/vehicle_profiles.json", encoding="utf-8") as f:
        user = json.load(f)[0]
    with open("data/raw/grid_patterns.json", encoding="utf-8") as f:
        grid = json.load(f)[0]

    optimizer = NSGA2Optimizer(n_variables=len(stations), n_objectives=3, pop_size=10, n_generations=5)
    results = optimizer.optimize(user, stations, grid, time_slot="peak")

    assert isinstance(results, list)
    assert len(results) > 0
    assert "objectives" in results[0]
    assert "variables" in results[0]


def test_nsga2_optimizer_handles_malformed_callback_history():
    """Test that optimizer handles malformed callback history gracefully."""
    with open("data/raw/stations_beijing.json", encoding="utf-8") as f:
        stations = json.load(f)[:5]
    with open("data/raw/vehicle_profiles.json", encoding="utf-8") as f:
        user = json.load(f)[0]
    with open("data/raw/grid_patterns.json", encoding="utf-8") as f:
        grid = json.load(f)[0]

    optimizer = NSGA2Optimizer(n_variables=len(stations), n_objectives=3, pop_size=10, n_generations=2)

    mock_res = MagicMock()
    mock_res.X = np.array([[0], [1]])
    mock_res.F = np.array([
        [1.0, 0.2, 0.3],
        [1.1, 0.25, 0.35],
    ])

    with patch("algorithm.core.iteration_history.IterationHistoryCallback") as MockCallback, \
         patch("algorithm.core.nsga2_optimizer.minimize", return_value=mock_res):
        mock_instance = MagicMock()
        mock_instance.history = "not_a_list"
        MockCallback.return_value = mock_instance

        results = optimizer.optimize(user, stations, grid, time_slot="peak")

        assert isinstance(results, list)
        assert optimizer.history == []
