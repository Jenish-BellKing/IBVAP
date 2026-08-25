"""
Event Pydantic schemas for API validation and serialization.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class EventStatus(str, Enum):
    """Event status enumeration."""
    NEW = "NEW"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"
    FALSE_POSITIVE = "FALSE_POSITIVE"


class EventSeverity(str, Enum):
    """Event severity enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EventBase(BaseModel):
    """Base event schema."""
    event_type: str = Field(..., max_length=50)
    camera_id: str = Field(..., max_length=50)
    zone_id: Optional[str] = Field(None, max_length=50)
    object_type: str = Field(..., max_length=50)
    tracking_id: Optional[str] = Field(None, max_length=50)
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    severity: EventSeverity = Field(default=EventSeverity.MEDIUM)


class EventCreate(EventBase):
    """Schema for creating a new event."""
    pass


class EventResponse(EventBase):
    """Schema for event response."""
    event_id: str
    status: EventStatus
    snapshot_path: Optional[str] = None
    clip_path: Optional[str] = None
    timestamp: datetime
    acknowledged_at: Optional[datetime] = None
    acknowledged_by: Optional[str] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EventAcknowledge(BaseModel):
    """Schema for acknowledging an event."""
    acknowledged_by: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class EventResolve(BaseModel):
    """Schema for resolving an event."""
    resolved_by: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None
