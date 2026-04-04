from pathlib import Path
import json
import sys

sys.path.append(str(Path(__file__).resolve().parents[2]))

from simulation.vehicle_generator import generate_vehicle_profiles, main as vehicle_main


def test_generate_vehicle_profiles_writes_expected_json(tmp_path):
    output = tmp_path / "vehicle_profiles.json"

    profiles = generate_vehicle_profiles(output, count=2)

    assert output.exists()
    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 2
    assert profiles == data
    assert data[0]["vehicle_id"] == "V001"
    assert "battery_level" in data[0]
    assert "user_type" in data[0]


def test_vehicle_generator_main_accepts_output_and_count(tmp_path):
    output = tmp_path / "vehicles_cli.json"

    vehicle_main(["--output", str(output), "--count", "2"])

    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 2
    assert data[1]["vehicle_id"] == "V002"
