# Schemas Package
from app.schemas.camera import CameraCreate, CameraUpdate, CameraResponse
from app.schemas.zone import ZoneCreate, ZoneUpdate, ZoneResponse
from app.schemas.event import EventResponse, EventCreate
from app.schemas.detection import DetectionResult, BoundingBox

__all__ = [
    "CameraCreate", "CameraUpdate", "CameraResponse",
    "ZoneCreate", "ZoneUpdate", "ZoneResponse",
    "EventResponse", "EventCreate",
    "DetectionResult", "BoundingBox"
]
