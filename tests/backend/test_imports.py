"""Test backend module imports to prevent regression."""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(project_root))


def test_import_main_app():
    """Test that main app can be imported from project root."""
    from backend.app.main import app
    assert app is not None


def test_import_routers():
    """Test that all routers can be imported."""
    from backend.app.routers import stations, recommendation, experiments
    assert stations.router is not None
    assert recommendation.router is not None
    assert experiments.router is not None


def test_import_services():
    """Test that all services can be imported."""
    from backend.app.services.data_fusion import data_service
    from backend.app.services.recommender import recommender_service
    assert data_service is not None
    assert recommender_service is not None


def test_import_algorithm():
    """Test that algorithm modules can be imported."""
    from algorithm.core.nsga3_optimizer import NSGA3Optimizer
    from algorithm.core.nsga2_optimizer import NSGA2Optimizer
    from algorithm.core.objectives import evaluate_recommendation
    assert NSGA3Optimizer is not None
    assert NSGA2Optimizer is not None
    assert evaluate_recommendation is not None
