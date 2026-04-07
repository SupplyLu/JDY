from fastapi import APIRouter, Query, HTTPException
from typing import Dict, Any

from ..models.schemas import RecommendationRequest, RecommendationResponse
from ..services.data_fusion import data_service
from ..services.recommender import recommender_service

router = APIRouter()


def infer_request_city(request: RecommendationRequest):
    all_cities = data_service.get_all_cities()
    if not all_cities:
        return None

    origin_lat = request.origin_latitude
    origin_lng = request.origin_longitude
    destination_lat = request.destination_latitude
    destination_lng = request.destination_longitude

    city_scores = {}
    for city in all_cities:
        city_stations = data_service.get_stations_by_city(city)
        if not city_stations:
            continue

        min_score = min(
            abs(station["latitude"] - origin_lat)
            + abs(station["longitude"] - origin_lng)
            + (
                abs(station["latitude"] - destination_lat)
                + abs(station["longitude"] - destination_lng)
                if destination_lat is not None and destination_lng is not None
                else 0
            )
            for station in city_stations
        )
        city_scores[city] = min_score

    if not city_scores:
        return None

    return min(city_scores, key=city_scores.get)


@router.post("/recommend", response_model=RecommendationResponse)
async def get_recommendation(
    request: RecommendationRequest,
    algorithm: str = Query("nsga3", description="Algorithm to use (nsga3, nsga2, nearest, cheapest, weighted)")
):
    """Get charging station recommendations based on user status and chosen algorithm."""

    request_city = infer_request_city(request)
    stations = data_service.get_stations_by_city(request_city) if request_city else data_service.get_all_stations()
    if not stations:
        # For testing empty states
        return RecommendationResponse(
            user_id="user_temp",
            algorithm=algorithm,
            recommendations=[]
        )

    grid = data_service.get_current_grid_status(request.time_preference)
    user_dict = request.model_dump()

    results = recommender_service.get_recommendations(
        user_dict=user_dict,
        stations=stations,
        grid=grid,
        algorithm=algorithm,
        time_preference=request.time_preference,
        data_service=data_service
    )

    return RecommendationResponse(
        user_id="user_temp",
        algorithm=algorithm,
        recommendations=results
    )

