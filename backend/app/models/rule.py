"""
Rule database model for intrusion detection rules.
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey, Time
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Rule(Base):
    """Rule model for intrusion detection configuration."""
    __tablename__ = "rules"

    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    zone_id = Column(String(50), ForeignKey("zones.id"), nullable=False)
    object_type = Column(String(50), nullable=False)  # person, car, truck, etc.
    severity = Column(String(20), default="medium")  # low, medium, high, critical
    time_start = Column(Time, nullable=True)  # Active time range start
    time_end = Column(Time, nullable=True)  # Active time range end
    action = Column(String(50), default="alert")  # alert, notify, log
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationship to zone
    zone = relationship("Zone", backref="rules")

    def __repr__(self):
        return f"<Rule(id={self.id}, object={self.object_type}, severity={self.severity})>"
