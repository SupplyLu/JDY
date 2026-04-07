import json
from pathlib import Path
from typing import List, Dict, Any, Optional

# Assuming backend runs from JDY root or has access to data/raw
DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "raw"
CITY_FILES = {
    "beijing": "stations_beijing.json",
    "shanghai": "stations_shanghai.json",
    "guangzhou": "stations_guangzhou.json",
    "shenzhen": "stations_shenzhen.json",
}


class DataFusionService:
    """Service to load and merge data from multiple sources."""

    def __init__(self):
        self.stations = []
        self.vehicles = []
        self.traffic = []
        self.grid = []
        self._load_data()

    def _load_city_stations(self, city: str, filename: str) -> List[Dict[str, Any]]:
        try:
            with open(DATA_DIR / filename, "r", encoding="utf-8") as f:
                city_stations = json.load(f)
        except Exception as e:
            print(f"Warning: Could not load station data for {city}: {e}")
            return []

        for station in city_stations:
            station.setdefault("city", city)
        return city_stations

    def _load_json_file(self, filename: str, fallback: Any):
        try:
            with open(DATA_DIR / filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load {filename}: {e}")
            return fallback

    def _load_data(self):
        """Load simulated data from JSON files."""
        stations = []
        for city, filename in CITY_FILES.items():
            stations.extend(self._load_city_stations(city, filename))
        self.stations = stations

        self.vehicles = self._load_json_file("vehicle_profiles.json", [])
        self.traffic = self._load_json_file("traffic_patterns.json", [])
        self.grid = self._load_json_file("grid_patterns.json", [])

    def get_all_stations(self) -> List[Dict[str, Any]]:
        return self.stations

    def get_stations_by_city(self, city: str) -> List[Dict[str, Any]]:
        normalized_city = city.strip().lower()
        return [station for station in self.stations if station.get("city", "").lower() == normalized_city]

    def get_all_cities(self) -> List[str]:
        return sorted({station.get("city") for station in self.stations if station.get("city")})

    def get_station(self, station_id: str) -> Optional[Dict[str, Any]]:
        for s in self.stations:
            if s.get("station_id") == station_id:
                return s
        return None

    def get_current_grid_status(self, time_slot: str = "peak") -> Dict[str, Any]:
        for g in self.grid:
            if g.get("time_slot") == time_slot:
                return g
        # Fallback
        return {"time_slot": time_slot, "load_level": "medium", "dispatch_cost": 0.1}


# Global singleton for simplicity in FastAPI
data_service = DataFusionService()
