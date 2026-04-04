from pathlib import Path
import json
import sys

sys.path.append(str(Path(__file__).resolve().parents[2]))

from simulation.traffic_generator import generate_traffic_patterns, main as traffic_main


def test_generate_traffic_patterns_writes_expected_json(tmp_path):
    output = tmp_path / "traffic_patterns.json"

    patterns = generate_traffic_patterns(output)

    assert output.exists()
    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 3
    assert patterns == data
    assert data[0]["time_slot"] == "peak"
    assert "congestion_index" in data[0]


def test_traffic_generator_main_accepts_output(tmp_path):
    output = tmp_path / "traffic_cli.json"

    traffic_main(["--output", str(output)])

    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 3
    assert data[2]["time_slot"] == "valley"
