from typing import List, Optional, Any
from pydantic import BaseModel, Field


class RecommendationRequest(BaseModel):
    """User request for charging station recommendations."""
    origin_latitude: float = Field(..., description="User current latitude")
    origin_longitude: float = Field(..., description="User current longitude")
    destination_latitude: Optional[float] = Field(None, description="User destination latitude")
    destination_longitude: Optional[float] = Field(None, description="User destination longitude")
    battery_level: float = Field(..., ge=0, le=100, description="Current battery percentage")
    battery_capacity: float = Field(60.0, description="Vehicle battery capacity in kWh")
    expected_charge_ratio: float = Field(0.5, ge=0.1, le=1.0, description="Expected charge amount ratio")
    time_preference: str = Field("peak", description="Time slot preference (peak/flat/valley)")
    price_sensitivity: float = Field(0.5, ge=0.0, le=1.0, description="Price sensitivity (0=low, 1=high)")


class RecommendationResult(BaseModel):
    """A single charging station recommendation."""
    station_id: str
    name: str
    latitude: float
    longitude: float
    distance_km: float
    system_cost: float
    user_satisfaction: float
    accessibility_rate: float
    queue_count: int
    available_piles: int
    total_piles: int


class RecommendationResponse(BaseModel):
    """Response containing multiple recommendations."""
    user_id: str
    algorithm: str
    recommendations: List[RecommendationResult]


class FeedbackRequest(BaseModel):
    """User feedback for a recommendation."""
    user_id: str = Field("user_temp", description="User identifier")
    station_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class ExperimentConfig(BaseModel):
    """Configuration for running an experiment."""
    generations: int = Field(50, ge=10, le=500)
    station_limit: int = Field(50, ge=10, le=500)
    algorithms: List[str] = Field(default=["nsga3", "nsga2", "nearest", "cheapest", "weighted"])
    time_slot: str = Field(default="peak")
