import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from backend.app.services import data_fusion as data_fusion_module
from backend.app.services.data_fusion import DataFusionService


def write_json(path: Path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def test_data_fusion_keeps_healthy_city_data_when_one_city_file_is_broken(tmp_path, monkeypatch):
    write_json(tmp_path / "stations_beijing.json", [{
        "station_id": "BJ001",
        "name": "北京站",
        "city": "beijing",
        "latitude": 39.9042,
        "longitude": 116.4074,
        "queue_count": 1,
        "available_piles": 1,
        "total_piles": 2,
    }])
    (tmp_path / "stations_shanghai.json").write_text("{bad json", encoding="utf-8")
    write_json(tmp_path / "stations_guangzhou.json", [])
    write_json(tmp_path / "stations_shenzhen.json", [])
    write_json(tmp_path / "vehicle_profiles.json", [])
    write_json(tmp_path / "traffic_patterns.json", [])
    write_json(tmp_path / "grid_patterns.json", [])

    monkeypatch.setattr(data_fusion_module, "DATA_DIR", tmp_path)

    service = DataFusionService()

    assert len(service.get_all_stations()) == 1
    assert service.get_all_cities() == ["beijing"]
    assert service.get_stations_by_city("beijing")[0]["station_id"] == "BJ001"
