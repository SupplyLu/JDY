from pathlib import Path
import sys
import json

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
