from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from .routers import stations, recommendation, experiments

app = FastAPI(
    title="Charging Station Recommendation API",
    description="API for multi-source influence factor charging station recommendation system (JDY Graduation Project)",
    version="0.1.0"
)

# Mount static files for offline map tiles
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")


# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stations.router, prefix="/api/v1", tags=["stations"])
app.include_router(recommendation.router, prefix="/api/v1", tags=["recommendation"])
app.include_router(experiments.router, prefix="/api/v1", tags=["experiments"])


@app.get("/")
async def root():
    return {"message": "Welcome to JDY Charging Station Recommendation API"}


@app.get("/health")
async def health_check():
    return {"status": "ok"}
