from pathlib import Path
import sys
import json

sys.path.append(str(Path(__file__).resolve().parents[2]))

from algorithm.experiments.experiment_runner import ExperimentRunner


def test_experiment_runner_executes_all_algorithms():
    """Test that experiment runner runs baseline and NSGA-III algorithms."""
    # Load small subset for testing
    data_path = Path("data/raw")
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
    data_path = Path("data/raw")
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
