from pathlib import Path
import sys
import json
import random
import argparse

# 添加项目根目录到 sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.paths import GRID_PATTERNS

SEED = 42
random.seed(SEED)

def generate_grid_patterns(output_path):
    """Generate simulated grid load profiles for different time slots."""

    patterns = [
        {
            "time_slot": "peak",
            "start_hour": 8,
            "end_hour": 10,
            "load_ratio": random.uniform(0.8, 0.95),
            "load_level": "high",
            "dispatch_cost": random.uniform(0.15, 0.25),
            "description": "早峰电网高负荷"
        },
        {
            "time_slot": "flat",
            "start_hour": 11,
            "end_hour": 17,
            "load_ratio": random.uniform(0.5, 0.7),
            "load_level": "medium",
            "dispatch_cost": random.uniform(0.05, 0.1),
            "description": "平峰电网中等负荷"
        },
        {
            "time_slot": "valley",
            "start_hour": 18,
            "end_hour": 6,
            "load_ratio": random.uniform(0.2, 0.4),
            "load_level": "low",
            "dispatch_cost": random.uniform(0.0, 0.05),
            "description": "夜间电网低负荷"
        }
    ]

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(patterns, f, ensure_ascii=False, indent=2)

    return patterns


def main(args=None):
    """CLI entry point for grid generator."""
    parser = argparse.ArgumentParser(description="Generate grid patterns")
    parser.add_argument("--output", type=str, default=None,
                        help="Output JSON file path")
    parsed = parser.parse_args(args)

    # 如果未指定输出路径，使用动态路径
    if parsed.output is None:
        parsed.output = str(GRID_PATTERNS)

    generate_grid_patterns(parsed.output)
    print(f"Generated grid patterns to {parsed.output}")


if __name__ == "__main__":
    main()