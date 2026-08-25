"""
Zone Pydantic schemas for API validation and serialization.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ZoneBase(BaseModel):
    """Base zone schema."""
    name: str = Field(..., min_length=1, max_length=255)
    camera_id: str = Field(..., max_length=50)
    zone_type: str = Field(default="restricted", max_length=50)
    polygon: List[List[int]] = Field(..., description="List of [x, y] coordinates")


class ZoneCreate(ZoneBase):
    """Schema for creating a new zone."""
    id: Optional[str] = Field(None, max_length=50)


class ZoneUpdate(BaseModel):
    """Schema for updating a zone."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    zone_type: Optional[str] = Field(None, max_length=50)
    polygon: Optional[List[List[int]]] = None
    is_active: Optional[bool] = None


class ZoneResponse(ZoneBase):
    """Schema for zone response."""
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
