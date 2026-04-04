import pytest
from httpx import AsyncClient, ASGITransport
from pathlib import Path
import sys

# Add backend to path
sys.path.append(str(Path(__file__).resolve().parents[2] / "backend"))

from app.main import app


@pytest.mark.asyncio
async def test_root_endpoint_returns_welcome():
    """Test that root endpoint returns welcome message."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/")

    assert response.status_code == 200
    assert "message" in response.json()
    assert "JDY" in response.json()["message"]


@pytest.mark.asyncio
async def test_health_check_returns_ok():
    """Test health check endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
