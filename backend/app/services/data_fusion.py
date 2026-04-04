import json
from pathlib import Path
from typing import List, Dict, Any

# Assuming backend runs from JDY root or has access to data/raw
DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "raw"

class DataFusionService:
    """Service to load and merge data from multiple sources."""

    def __init__(self):
        self.stations = []
        self.vehicles = []
        self.traffic = []
        self.grid = []
        self._load_data()

    def _load_data(self):
        """Load simulated data from JSON files."""
        try:
            with open(DATA_DIR / "stations_beijing.json", "r", encoding="utf-8") as f:
                self.stations = json.load(f)

            with open(DATA_DIR / "vehicle_profiles.json", "r", encoding="utf-8") as f:
                self.vehicles = json.load(f)

            with open(DATA_DIR / "traffic_patterns.json", "r", encoding="utf-8") as f:
                self.traffic = json.load(f)

            with open(DATA_DIR / "grid_patterns.json", "r", encoding="utf-8") as f:
                self.grid = json.load(f)
        except Exception as e:
            print(f"Warning: Could not load data files: {e}")
            # Provide empty fallbacks for testing
            self.stations = []
            self.vehicles = []
            self.traffic = []
            self.grid = []

    def get_all_stations(self) -> List[Dict[str, Any]]:
        return self.stations

    def get_station(self, station_id: str) -> Dict[str, Any]:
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
