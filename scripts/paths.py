"""
JDY 项目路径工具

所有路径基于此文件位置动态计算，确保项目可在任意目录运行。
"""
from pathlib import Path

# 项目根目录（此文件位于 scripts/ 目录下）
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# 数据目录
DATA_DIR = PROJECT_ROOT / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"

# 源码目录
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
ALGORITHM_DIR = PROJECT_ROOT / "algorithm"
SIMULATION_DIR = PROJECT_ROOT / "simulation"
TESTS_DIR = PROJECT_ROOT / "tests"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"

# 运行时目录
LOGS_DIR = PROJECT_ROOT / "logs"
VENV_DIR = PROJECT_ROOT / ".venv"

# 数据文件路径
STATIONS_BEIJING = DATA_RAW_DIR / "stations_beijing.json"
STATIONS_SHANGHAI = DATA_RAW_DIR / "stations_shanghai.json"
STATIONS_GUANGZHOU = DATA_RAW_DIR / "stations_guangzhou.json"
STATIONS_SHENZHEN = DATA_RAW_DIR / "stations_shenzhen.json"
VEHICLE_PROFILES = DATA_RAW_DIR / "vehicle_profiles.json"
TRAFFIC_PATTERNS = DATA_RAW_DIR / "traffic_patterns.json"
GRID_PATTERNS = DATA_RAW_DIR / "grid_patterns.json"


def ensure_data_dirs():
    """确保数据目录存在"""
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def ensure_runtime_dirs():
    """确保运行时目录存在"""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)


def get_data_file(filename: str) -> Path:
    """获取 data/raw 目录下的文件路径"""
    return DATA_RAW_DIR / filename


def get_station_file(city: str) -> Path:
    """根据城市名获取站点数据文件路径"""
    city_files = {
        "beijing": STATIONS_BEIJING,
        "shanghai": STATIONS_SHANGHAI,
        "guangzhou": STATIONS_GUANGZHOU,
        "shenzhen": STATIONS_SHENZHEN,
    }
    city_lower = city.lower().strip()
    if city_lower not in city_files:
        raise ValueError(f"Unsupported city: {city}. Supported: {list(city_files.keys())}")
    return city_files[city_lower]


# 初始化时创建必要目录
ensure_data_dirs()
ensure_runtime_dirs()
