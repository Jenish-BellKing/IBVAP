"""
Zone database model for virtual restricted areas.
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import json


class Zone(Base):
    """Zone model for virtual restricted areas and fences."""
    __tablename__ = "zones"

    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    camera_id = Column(String(50), ForeignKey("cameras.id"), nullable=False)
    zone_type = Column(String(50), default="restricted")  # restricted, fence, safe
    polygon_json = Column(Text, nullable=False)  # JSON string of polygon coordinates
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationship to camera
    camera = relationship("Camera", backref="zones")

    @property
    def polygon(self) -> list:
        """Get polygon coordinates as list."""
        return json.loads(self.polygon_json) if self.polygon_json else []

    @polygon.setter
    def polygon(self, value: list):
        """Set polygon coordinates from list."""
        self.polygon_json = json.dumps(value)

    def __repr__(self):
        return f"<Zone(id={self.id}, name={self.name}, type={self.zone_type})>"
