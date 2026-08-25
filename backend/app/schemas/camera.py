"""
Camera Pydantic schemas for API validation and serialization.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CameraBase(BaseModel):
    """Base camera schema."""
    name: str = Field(..., min_length=1, max_length=255)
    location: Optional[str] = Field(None, max_length=500)
    stream_url: str = Field(..., max_length=1000)


class CameraCreate(CameraBase):
    """Schema for creating a new camera."""
    id: Optional[str] = Field(None, max_length=50)


class CameraUpdate(BaseModel):
    """Schema for updating a camera."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    location: Optional[str] = Field(None, max_length=500)
    stream_url: Optional[str] = Field(None, max_length=1000)
    is_active: Optional[bool] = None


class CameraResponse(CameraBase):
    """Schema for camera response."""
    id: str
    status: str
    last_seen: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
