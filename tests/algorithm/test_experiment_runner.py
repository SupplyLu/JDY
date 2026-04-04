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
    assert "hv" in results["nsga3"]["metrics"]
    assert "avg_cost" in results["nsga3"]["metrics"]
    assert "avg_satisfaction" in results["nsga3"]["metrics"]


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
