from pathlib import Path
import json
import random
import argparse

SEED = 42
random.seed(SEED)

def generate_stations(output_path, count=240):
    """Generate simulated charging station data for Beijing area."""

    stations = []
    districts = ["朝阳区", "海淀区", "东城区", "西城区", "丰台区", "石景山区", "昌平区", "通州区"]

    for i in range(count):
        station_id = f"S{i+1:03d}"
        district = random.choice(districts)

        # Simulate realistic coordinates (Beijing roughly 39.9°N, 116.4°E)
        base_lat = 39.9 + random.uniform(-0.2, 0.2)
        base_lon = 116.4 + random.uniform(-0.2, 0.2)

        # Vary number of piles based on station type
        fast_piles = random.randint(2, 8)
        slow_piles = random.randint(0, 4)
        total_piles = fast_piles + slow_piles
        available_piles = random.randint(0, total_piles)
        queue_count = random.randint(0, 10)

        station = {
            "station_id": station_id,
            "name": f"{district}充电站{station_id}",
            "latitude": round(base_lat, 6),
            "longitude": round(base_lon, 6),
            "total_piles": total_piles,
            "fast_piles": fast_piles,
            "slow_piles": slow_piles,
            "available_piles": available_piles,
            "queue_count": queue_count,
            "price_peak": 1.5 + random.uniform(-0.2, 0.2),
            "price_flat": 0.8 + random.uniform(-0.1, 0.1),
            "price_valley": 0.4 + random.uniform(-0.1, 0.1),
            "service_score": round(random.uniform(3.5, 5.0), 1),
            "district": district
        }

        stations.append(station)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(stations, f, ensure_ascii=False, indent=2)

    return stations


def main(args=None):
    """CLI entry point for station generator."""
    parser = argparse.ArgumentParser(description="Generate charging station data")
    parser.add_argument("--output", type=str, default="data/raw/stations_beijing.json",
                        help="Output JSON file path")
    parser.add_argument("--count", type=int, default=240,
                        help="Number of stations to generate")
    parsed = parser.parse_args(args)

    generate_stations(parsed.output, parsed.count)
    print(f"Generated {parsed.count} stations to {parsed.output}")


if __name__ == "__main__":
    main()