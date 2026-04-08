from pathlib import Path
import sys
import json
import random
import argparse

# 添加项目根目录到 sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.paths import TRAFFIC_PATTERNS

SEED = 42
random.seed(SEED)

def generate_traffic_patterns(output_path):
    """Generate simulated traffic patterns for different time slots."""

    patterns = [
        {
            "time_slot": "peak",
            "start_hour": 7,
            "end_hour": 9,
            "congestion_index": random.uniform(0.8, 1.0),
            "estimated_minutes": 15 + random.uniform(-5, 10),
            "description": "早晚高峰拥堵"
        },
        {
            "time_slot": "flat",
            "start_hour": 10,
            "end_hour": 16,
            "congestion_index": random.uniform(0.4, 0.6),
            "estimated_minutes": 10 + random.uniform(-3, 5),
            "description": "平峰时段"
        },
        {
            "time_slot": "valley",
            "start_hour": 17,
            "end_hour": 21,
            "congestion_index": random.uniform(0.2, 0.4),
            "estimated_minutes": 8 + random.uniform(-2, 3),
            "description": "夜间低峰"
        }
    ]

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(patterns, f, ensure_ascii=False, indent=2)

    return patterns


def main(args=None):
    """CLI entry point for traffic generator."""
    parser = argparse.ArgumentParser(description="Generate traffic patterns")
    parser.add_argument("--output", type=str, default=None,
                        help="Output JSON file path")
    parsed = parser.parse_args(args)

    # 如果未指定输出路径，使用动态路径
    if parsed.output is None:
        parsed.output = str(TRAFFIC_PATTERNS)

    generate_traffic_patterns(parsed.output)
    print(f"Generated traffic patterns to {parsed.output}")


if __name__ == "__main__":
    main()