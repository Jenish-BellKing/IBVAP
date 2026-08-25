"""
Event database model for intrusion and security events.
"""
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Event(Base):
    """Event model for intrusion and security events."""
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(50), unique=True, index=True, nullable=False)  # EVT-00125
    event_type = Column(String(50), nullable=False)  # INTRUSION, LOITERING, etc.
    camera_id = Column(String(50), ForeignKey("cameras.id"), nullable=False)
    zone_id = Column(String(50), ForeignKey("zones.id"), nullable=True)
    object_type = Column(String(50), nullable=False)  # person, car, etc.
    tracking_id = Column(String(50), nullable=True)  # P023, V001, etc.
    confidence = Column(Float, nullable=True)
    severity = Column(String(20), default="medium")  # low, medium, high, critical
    status = Column(String(20), default="NEW")  # NEW, ACKNOWLEDGED, RESOLVED, FALSE_POSITIVE
    snapshot_path = Column(String(500), nullable=True)
    clip_path = Column(String(500), nullable=True)
    metadata_json = Column(Text, nullable=True)  # Additional event data
    timestamp = Column(DateTime, server_default=func.now())
    acknowledged_at = Column(DateTime, nullable=True)
    acknowledged_by = Column(String(100), nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    camera = relationship("Camera", backref="events")
    zone = relationship("Zone", backref="events")

    def __repr__(self):
        return f"<Event(id={self.event_id}, type={self.event_type}, status={self.status})>"
