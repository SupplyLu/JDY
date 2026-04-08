from pathlib import Path
import sys
import json
import random
import argparse

# 添加项目根目录到 sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.paths import DATA_RAW_DIR, get_station_file

SEED = 42
random.seed(SEED)

CITY_CONFIGS = {
    "beijing": {
        "name": "北京",
        "prefix": "BJ",
        "center": [39.9042, 116.4074],
        "districts": ["海淀区", "朝阳区", "西城区", "东城区", "丰台区", "石景山区"],
        "bounds": {
            "lat_min": 39.4,
            "lat_max": 40.2,
            "lng_min": 115.8,
            "lng_max": 117.2
        }
    },
    "shanghai": {
        "name": "上海",
        "prefix": "SH",
        "center": [31.2304, 121.4737],
        "districts": ["浦东新区", "黄浦区", "徐汇区", "静安区", "长宁区", "闵行区"],
        "bounds": {
            "lat_min": 30.8,
            "lat_max": 31.6,
            "lng_min": 120.8,
            "lng_max": 122.0
        }
    },
    "guangzhou": {
        "name": "广州",
        "prefix": "GZ",
        "center": [23.1291, 113.2644],
        "districts": ["天河区", "越秀区", "海珠区", "白云区", "番禺区", "黄埔区"],
        "bounds": {
            "lat_min": 22.8,
            "lat_max": 23.5,
            "lng_min": 112.8,
            "lng_max": 113.8
        }
    },
    "shenzhen": {
        "name": "深圳",
        "prefix": "SZ",
        "center": [22.5431, 114.0579],
        "districts": ["南山区", "福田区", "罗湖区", "宝安区", "龙岗区", "龙华区"],
        "bounds": {
            "lat_min": 22.4,
            "lat_max": 22.9,
            "lng_min": 113.7,
            "lng_max": 114.6
        }
    }
}


def generate_stations(output_path, city="beijing", count=240):
    """Generate simulated charging station data for the given city."""
    if city not in CITY_CONFIGS:
        raise ValueError(f"Unsupported city: {city}")

    config = CITY_CONFIGS[city]
    bounds = config["bounds"]
    districts = config["districts"]
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    stations = []

    for i in range(count):
        station_id = f"{config['prefix']}{i + 1:03d}"
        district = random.choice(districts)
        latitude = random.uniform(bounds["lat_min"], bounds["lat_max"])
        longitude = random.uniform(bounds["lng_min"], bounds["lng_max"])

        fast_piles = random.randint(2, 8)
        slow_piles = random.randint(0, 4)
        total_piles = fast_piles + slow_piles
        available_piles = random.randint(0, total_piles)
        queue_count = random.randint(0, 10)

        station = {
            "station_id": station_id,
            "name": f"{district}充电站{station_id}",
            "city": city,
            "city_name": config["name"],
            "district": district,
            "latitude": round(latitude, 6),
            "longitude": round(longitude, 6),
            "total_piles": total_piles,
            "fast_piles": fast_piles,
            "slow_piles": slow_piles,
            "available_piles": available_piles,
            "queue_count": queue_count,
            "price_peak": round(1.5 + random.uniform(-0.2, 0.2), 2),
            "price_flat": round(0.8 + random.uniform(-0.1, 0.1), 2),
            "price_valley": round(0.4 + random.uniform(-0.1, 0.1), 2),
            "service_score": round(random.uniform(3.5, 5.0), 1)
        }

        stations.append(station)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(stations, f, ensure_ascii=False, indent=2)

    return stations



def main(args=None):
    """CLI entry point for station generator."""
    parser = argparse.ArgumentParser(description="Generate charging station data")
    parser.add_argument("--city", type=str, default="beijing", choices=sorted(CITY_CONFIGS.keys()), help="City key")
    parser.add_argument("--output", type=str, default=None, help="Output JSON file path")
    parser.add_argument("--count", type=int, default=240, help="Number of stations to generate")
    parsed = parser.parse_args(args)

    # 如果未指定输出路径，使用动态路径
    if parsed.output is None:
        parsed.output = str(get_station_file(parsed.city))

    generate_stations(parsed.output, city=parsed.city, count=parsed.count)
    print(f"Generated {parsed.count} {parsed.city} stations to {parsed.output}")


if __name__ == "__main__":
    main()
