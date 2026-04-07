from pathlib import Path
import json
import sys

sys.path.append(str(Path(__file__).resolve().parents[2]))

from simulation.station_generator import generate_stations, main as station_main


def test_generate_stations_writes_expected_json(tmp_path):
    output = tmp_path / "stations_shanghai.json"

    stations = generate_stations(output, city="shanghai", count=3)

    assert output.exists()
    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 3
    assert stations == data

    # Check new city fields
    assert data[0]["city"] == "shanghai"
    assert data[0]["city_name"] == "上海"
    assert data[0]["station_id"].startswith("S")
    assert "longitude" in data[0]
    assert "fast_piles" in data[0]


def test_station_generator_main_accepts_city_output_and_count(tmp_path):
    output = tmp_path / "stations_cli.json"

    station_main(["--city", "guangzhou", "--output", str(output), "--count", "2"])

    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 2
    assert data[1]["city"] == "guangzhou"
    assert data[1]["city_name"] == "广州"
