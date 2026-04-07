from fastapi import APIRouter, HTTPException, Query
from typing import List, Any, Dict, Optional

from ..services.data_fusion import data_service

router = APIRouter()


@router.get("/stations", response_model=List[Dict[str, Any]])
async def get_stations(
    city: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
):
    """Get list of charging stations."""
    stations = data_service.get_stations_by_city(city) if city else data_service.get_all_stations()
    return stations[:limit]


@router.get("/cities", response_model=Dict[str, List[str]])
async def get_cities():
    """Get all supported cities."""
    return {"cities": data_service.get_all_cities()}


@router.get("/stations/{station_id}", response_model=Dict[str, Any])
async def get_station(station_id: str):
    """Get specific charging station details."""
    station = data_service.get_station(station_id)
    if not station:
        raise HTTPException(status_code=404, detail="Station not found")
    return station
