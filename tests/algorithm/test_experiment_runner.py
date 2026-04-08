from pathlib import Path
import sys
import json

sys.path.append(str(Path(__file__).resolve().parents[2]))

from algorithm.experiments.experiment_runner import ExperimentRunner
from scripts.paths import DATA_RAW_DIR


def test_experiment_runner_executes_all_algorithms():
    """Test that experiment runner runs baseline and NSGA-III algorithms."""
    # Load small subset for testing
    data_path = DATA_RAW_DIR
    with open(data_path / "stations_beijing.json", encoding="utf-8") as f:
        stations = json.load(f)[:10]
    with open(data_path / "vehicle_profiles.json", encoding="utf-8") as f:
        users = json.load(f)[:1]
    with open(data_path / "grid_patterns.json", encoding="utf-8") as f:
        grid = json.load(f)[0]

    runner = ExperimentRunner(stations, users, grid, "peak")

    # Override generations for quick test
    results = runner.run_comparison(n_generations=2)

    assert "nsga3" in results
    assert "nearest" in results
    assert "cheapest" in results
    assert "weighted" in results

    # Verify metrics structure
    assert "hv_mean" in results["nsga3"]["metrics"]
    assert "avg_cost" in results["nsga3"]["metrics"]
    assert "avg_satisfaction" in results["nsga3"]["metrics"]

    # Verify pareto_front structure
    assert isinstance(results["nsga3"]["pareto_front"], list)
    if len(results["nsga3"]["pareto_front"]) > 0:
        point = results["nsga3"]["pareto_front"][0]
        assert isinstance(point, dict)
        assert "system_cost" in point
        assert "user_satisfaction" in point
        assert "accessibility_rate" in point
        # Verify it reversed the minimization properly (values <= 1 for ratio metrics)
        assert 0 <= point["user_satisfaction"] <= 1
        assert 0 <= point["accessibility_rate"] <= 1


def test_experiment_runner_generates_comparison_report(tmp_path):
    """Test that runner can export results to JSON."""
    data_path = DATA_RAW_DIR
    with open(data_path / "stations_beijing.json", encoding="utf-8") as f:
        stations = json.load(f)[:5]
    with open(data_path / "vehicle_profiles.json", encoding="utf-8") as f:
        users = json.load(f)[:1]
    with open(data_path / "grid_patterns.json", encoding="utf-8") as f:
        grid = json.load(f)[0]

    runner = ExperimentRunner(stations, users, grid, "peak")
    results = runner.run_comparison(n_generations=1)

    output_file = tmp_path / "experiment_report.json"
    runner.save_report(results, output_file)

    assert output_file.exists()
    loaded = json.loads(output_file.read_text(encoding="utf-8"))
    assert "algorithms" in loaded
    assert "nsga3" in loaded["algorithms"]
    assert "best_hv_mean" in loaded["summary"]


def test_experiment_runner_returns_iteration_history():
    """Test that experiment runner captures iteration history for NSGA-III and NSGA-II."""
    data_path = DATA_RAW_DIR
    with open(data_path / "stations_beijing.json", encoding="utf-8") as f:
        stations = json.load(f)[:10]
    with open(data_path / "vehicle_profiles.json", encoding="utf-8") as f:
        users = json.load(f)[:1]
    with open(data_path / "grid_patterns.json", encoding="utf-8") as f:
        grid = json.load(f)[0]

    runner = ExperimentRunner(stations, users, grid, "peak")
    results = runner.run_comparison(n_generations=2)

    # Verify iteration_history exists in results
    assert "iteration_history" in results["nsga3"]
    assert "iteration_history" in results["nsga2"]

    # Verify history length matches n_generations
    assert len(results["nsga3"]["iteration_history"]) == 2
    assert len(results["nsga2"]["iteration_history"]) == 2

    # Verify structure of history items
    for history in [results["nsga3"]["iteration_history"], results["nsga2"]["iteration_history"]]:
        for item in history:
            assert "generation" in item
            assert "hypervolume" in item
            assert "pareto_front" in item
            assert isinstance(item["pareto_front"], list)

    # Verify generation numbering starts at 1
    assert results["nsga3"]["iteration_history"][0]["generation"] == 1
    assert results["nsga2"]["iteration_history"][0]["generation"] == 1
