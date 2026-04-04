from pathlib import Path
import json
import sys

sys.path.append(str(Path(__file__).resolve().parents[2]))

from simulation.grid_generator import generate_grid_patterns, main as grid_main


def test_generate_grid_patterns_writes_expected_json(tmp_path):
    output = tmp_path / "grid_patterns.json"

    patterns = generate_grid_patterns(output)

    assert output.exists()
    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 3
    assert patterns == data
    assert data[0]["time_slot"] == "peak"
    assert "load_ratio" in data[0]


def test_grid_generator_main_accepts_output(tmp_path):
    output = tmp_path / "grid_cli.json"

    grid_main(["--output", str(output)])

    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 3
    assert data[2]["load_level"] == "low"
