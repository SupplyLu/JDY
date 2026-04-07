import pytest
from httpx import AsyncClient, ASGITransport
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from app.main import app


@pytest.mark.asyncio
async def test_get_stations_returns_list():
    """Test that GET /stations returns list of charging stations."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/stations")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Check station structure
    if len(data) > 0:
        assert "station_id" in data[0]
        assert "name" in data[0]
        assert "latitude" in data[0]
        assert "longitude" in data[0]


@pytest.mark.asyncio
async def test_get_stations_with_limit():
    """Test that limit parameter works."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/stations?limit=5")

    assert response.status_code == 200
    data = response.json()
    assert len(data) <= 5


@pytest.mark.asyncio
async def test_get_stations_by_city_returns_only_matching_city():
    """Test that city filter returns only stations for that city."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/stations?city=shanghai")

    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert all(station["city"] == "shanghai" for station in data)


@pytest.mark.asyncio
async def test_get_cities_returns_all_supported_cities():
    """Test that GET /cities returns all loaded cities."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/cities")

    assert response.status_code == 200
    data = response.json()
    assert data == {
        "cities": ["beijing", "guangzhou", "shanghai", "shenzhen"]
    }


@pytest.mark.asyncio
async def test_get_station_by_id_returns_station():
    """Test that GET /stations/{id} returns specific station."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # First get all stations
        all_response = await client.get("/api/v1/stations?limit=1")
        stations = all_response.json()
        if len(stations) == 0:
            pytest.skip("No stations available")

        station_id = stations[0]["station_id"]

        # Then get specific station
        response = await client.get(f"/api/v1/stations/{station_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["station_id"] == station_id


@pytest.mark.asyncio
async def test_get_station_by_id_not_found():
    """Test that non-existent station returns 404."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/stations/NONEXISTENT")

    assert response.status_code == 404
