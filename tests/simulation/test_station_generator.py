from pathlib import Path
import json
import sys

sys.path.append(str(Path(__file__).resolve().parents[2]))

from simulation.station_generator import generate_stations, main as station_main


def test_generate_stations_writes_expected_json(tmp_path):
    output = tmp_path / "stations_beijing.json"

    stations = generate_stations(output, count=3)

    assert output.exists()
    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 3
    assert stations == data
    assert data[0]["station_id"] == "S001"
    assert "longitude" in data[0]
    assert "fast_piles" in data[0]


def test_station_generator_main_accepts_output_and_count(tmp_path):
    output = tmp_path / "stations_cli.json"

    station_main(["--output", str(output), "--count", "2"])

    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 2
    assert data[1]["station_id"] == "S002"
