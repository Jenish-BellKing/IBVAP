"""
Camera database model.
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from app.core.database import Base
from datetime import datetime


class Camera(Base):
    """Camera model representing IP CCTV cameras."""
    __tablename__ = "cameras"

    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    location = Column(String(500), nullable=True)
    stream_url = Column(String(1000), nullable=False)
    status = Column(String(20), default="offline")  # online, offline, error
    last_seen = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<Camera(id={self.id}, name={self.name}, status={self.status})>"
