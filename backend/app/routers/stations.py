from fastapi import APIRouter, HTTPException, Query
from typing import List, Any, Dict

from app.services.data_fusion import data_service

router = APIRouter()

@router.get("/stations", response_model=List[Dict[str, Any]])
async def get_stations(limit: int = Query(50, ge=1, le=500)):
    """Get list of charging stations."""
    stations = data_service.get_all_stations()
    return stations[:limit]

@router.get("/stations/{station_id}", response_model=Dict[str, Any])
async def get_station(station_id: str):
    """Get specific charging station details."""
    station = data_service.get_station(station_id)
    if not station:
        raise HTTPException(status_code=404, detail="Station not found")
    return station
