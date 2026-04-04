from fastapi import APIRouter, Query, HTTPException
from typing import Dict, Any

from app.models.schemas import RecommendationRequest, RecommendationResponse
from app.services.data_fusion import data_service
from app.services.recommender import recommender_service

router = APIRouter()


@router.post("/recommend", response_model=RecommendationResponse)
async def get_recommendation(
    request: RecommendationRequest,
    algorithm: str = Query("nsga3", description="Algorithm to use (nsga3, nsga2, nearest, cheapest, weighted)")
):
    """Get charging station recommendations based on user status and chosen algorithm."""

    stations = data_service.get_all_stations()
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

