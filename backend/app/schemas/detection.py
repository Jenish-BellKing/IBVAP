"""
Detection Pydantic schemas for AI inference results.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ObjectType(str, Enum):
    """Detected object types."""
    PERSON = "person"
    CAR = "car"
    MOTORCYCLE = "motorcycle"
    BUS = "bus"
    TRUCK = "truck"
    BICYCLE = "bicycle"


class BoundingBox(BaseModel):
    """Bounding box coordinates."""
    x1: float = Field(..., description="Top-left x coordinate")
    y1: float = Field(..., description="Top-left y coordinate")
    x2: float = Field(..., description="Bottom-right x coordinate")
    y2: float = Field(..., description="Bottom-right y coordinate")

    @property
    def width(self) -> float:
        return self.x2 - self.x1

    @property
    def height(self) -> float:
        return self.y2 - self.y1

    @property
    def center(self) -> tuple[float, float]:
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)

    @property
    def area(self) -> float:
        return self.width * self.height


class DetectionResult(BaseModel):
    """Single detection result."""
    class_name: str = Field(..., description="Detected class name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence")
    bbox: BoundingBox = Field(..., description="Bounding box")
    timestamp: datetime = Field(default_factory=datetime.now)
    camera_id: Optional[str] = None

    class Config:
        from_attributes = True


class DetectionFrame(BaseModel):
    """Frame with multiple detections."""
    frame_id: int
    timestamp: datetime = Field(default_factory=datetime.now)
    camera_id: str
    detections: List[DetectionResult] = []
    frame_shape: Optional[List[int]] = None  # [height, width, channels]


class TrackResult(BaseModel):
    """Tracking result for a single object."""
    track_id: str = Field(..., description="Unique tracking ID")
    class_name: str = Field(..., description="Object class")
    confidence: float = Field(..., ge=0.0, le=1.0)
    bbox: BoundingBox = Field(..., description="Current bounding box")
    trajectory: List[List[float]] = Field(default_factory=list, description="History of center positions")
    age: int = Field(default=0, description="Frames since first detection")
    hits: int = Field(default=1, description="Number of detection hits")
    timestamp: datetime = Field(default_factory=datetime.now)
    camera_id: Optional[str] = None

    class Config:
        from_attributes = True


class TrackingFrame(BaseModel):
    """Frame with tracking results."""
    frame_id: int
    timestamp: datetime = Field(default_factory=datetime.now)
    camera_id: str
    tracks: List[TrackResult] = []
    frame_shape: Optional[List[int]] = None
