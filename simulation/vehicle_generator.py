from pathlib import Path
import sys
import json
import random
import argparse

# 添加项目根目录到 sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.paths import VEHICLE_PROFILES

SEED = 42
random.seed(SEED)

def generate_vehicle_profiles(output_path, count=60):
    """Generate simulated vehicle user profiles."""

    profiles = []
    user_types = ["commute", "long_trip", "random_trip"]
    time_preferences = ["morning_evening", "afternoon", "night"]

    for i in range(count):
        vehicle_id = f"V{i+1:03d}"

        # Random origin within Beijing
        origin_lat = 39.9 + random.uniform(-0.2, 0.2)
        origin_lon = 116.4 + random.uniform(-0.2, 0.2)

        # Random destination
        dest_lat = 39.9 + random.uniform(-0.2, 0.2)
        dest_lon = 116.4 + random.uniform(-0.2, 0.2)

        # Vehicle characteristics
        battery_capacity = random.choice([60, 70, 80, 100])  # kWh
        current_battery = random.randint(10, 80)  # percentage
        battery_level = current_battery

        expected_charge_ratio = random.uniform(0.5, 0.9)  # How much to charge
        expected_charge_wh = battery_capacity * expected_charge_ratio
        range_km = (current_battery / 100) * 400  # Assume 400km full range

        profile = {
            "vehicle_id": vehicle_id,
            "origin_latitude": round(origin_lat, 6),
            "origin_longitude": round(origin_lon, 6),
            "destination_latitude": round(dest_lat, 6),
            "destination_longitude": round(dest_lon, 6),
            "battery_capacity": battery_capacity,
            "battery_level": battery_level,
            "expected_charge_ratio": round(expected_charge_ratio, 2),
            "range_km": round(range_km, 1),
            "user_type": random.choice(user_types),
            "time_preference": random.choice(time_preferences),
            "price_sensitivity": round(random.uniform(0.1, 1.0), 1)
        }

        profiles.append(profile)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)

    return profiles


def main(args=None):
    """CLI entry point for vehicle generator."""
    parser = argparse.ArgumentParser(description="Generate vehicle profiles")
    parser.add_argument("--output", type=str, default=None,
                        help="Output JSON file path")
    parser.add_argument("--count", type=int, default=60,
                        help="Number of vehicle profiles to generate")
    parsed = parser.parse_args(args)

    # 如果未指定输出路径，使用动态路径
    if parsed.output is None:
        parsed.output = str(VEHICLE_PROFILES)

    generate_vehicle_profiles(parsed.output, parsed.count)
    print(f"Generated {parsed.count} vehicle profiles to {parsed.output}")


if __name__ == "__main__":
    main()