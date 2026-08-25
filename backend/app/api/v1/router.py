"""
API v1 router aggregating all endpoints.
"""
from fastapi import APIRouter
from app.api.v1.endpoints import cameras, zones, events, health

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(cameras.router, prefix="/cameras", tags=["cameras"])
api_router.include_router(zones.router, prefix="/zones", tags=["zones"])
api_router.include_router(events.router, prefix="/events", tags=["events"])
api_router.include_router(health.router, prefix="", tags=["health"])
