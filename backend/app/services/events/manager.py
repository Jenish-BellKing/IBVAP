"""
Event management service for intrusion events.
"""
import os
import cv2
import json
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path
import logging
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.camera import Camera
from app.models.zone import Zone

logger = logging.getLogger(__name__)


class EventManager:
    """
    Manages intrusion and security events.
    """

    def __init__(self, evidence_dir: str = "./evidence"):
        """
        Initialize event manager.

        Args:
            evidence_dir: Directory to store evidence snapshots and clips
        """
        self.evidence_dir = Path(evidence_dir)
        self.snapshots_dir = self.evidence_dir / "snapshots"
        self.clips_dir = self.evidence_dir / "clips"

        # Create directories
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
        self.clips_dir.mkdir(parents=True, exist_ok=True)

        # Event ID counter
        self._event_counter = 0

        # Cooldown tracking to prevent duplicate events
        self._recent_events: Dict[str, datetime] = {}
        self._cooldown_seconds = 5

    def generate_event_id(self) -> str:
        """Generate a unique event ID."""
        self._event_counter += 1
        return f"EVT-{self._event_counter:05d}"

    def create_event(
        self,
        db: Session,
        event_type: str,
        camera_id: str,
        zone_id: Optional[str],
        object_type: str,
        tracking_id: Optional[str],
        confidence: float,
        severity: str = "medium",
        snapshot: Optional[any] = None,
        metadata: Optional[dict] = None
    ) -> Event:
        """
        Create a new intrusion event.

        Args:
            db: Database session
            event_type: Type of event (INTRUSION, LOITERING, etc.)
            camera_id: Camera ID
            zone_id: Zone ID
            object_type: Object type (person, car, etc.)
            tracking_id: Tracking ID
            confidence: Detection confidence
            severity: Event severity
            snapshot: OpenCV frame for evidence
            metadata: Additional metadata

        Returns:
            Created Event object
        """
        # Check for recent duplicate events
        event_key = f"{camera_id}_{zone_id}_{tracking_id}"
        if event_key in self._recent_events:
            time_since_last = (datetime.now() - self._recent_events[event_key]).total_seconds()
            if time_since_last < self._cooldown_seconds:
                logger.debug(f"Skipping duplicate event: {event_key}")
                return None

        # Generate event ID
        event_id = self.generate_event_id()

        # Save snapshot if provided
        snapshot_path = None
        if snapshot is not None:
            snapshot_filename = f"{event_id}.jpg"
            snapshot_path = str(self.snapshots_dir / snapshot_filename)
            cv2.imwrite(snapshot_path, snapshot)
            logger.info(f"Saved evidence snapshot: {snapshot_path}")

        # Create event record
        event = Event(
            event_id=event_id,
            event_type=event_type,
            camera_id=camera_id,
            zone_id=zone_id,
            object_type=object_type,
            tracking_id=tracking_id,
            confidence=confidence,
            severity=severity,
            status="NEW",
            snapshot_path=snapshot_path,
            metadata_json=json.dumps(metadata) if metadata else None,
            timestamp=datetime.now()
        )

        db.add(event)
        db.commit()
        db.refresh(event)

        # Track recent event
        self._recent_events[event_key] = datetime.now()

        logger.info(f"Created event: {event_id} - {event_type} - {severity}")

        return event

    def get_event(self, db: Session, event_id: str) -> Optional[Event]:
        """Get an event by ID."""
        return db.query(Event).filter(Event.event_id == event_id).first()

    def get_events(
        self,
        db: Session,
        camera_id: Optional[str] = None,
        zone_id: Optional[str] = None,
        event_type: Optional[str] = None,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Event]:
        """
        Query events with filters.

        Args:
            db: Database session
            camera_id: Filter by camera
            zone_id: Filter by zone
            event_type: Filter by event type
            status: Filter by status
            severity: Filter by severity
            start_time: Filter events after this time
            end_time: Filter events before this time
            limit: Maximum number of results
            offset: Offset for pagination

        Returns:
            List of matching events
        """
        query = db.query(Event)

        if camera_id:
            query = query.filter(Event.camera_id == camera_id)
        if zone_id:
            query = query.filter(Event.zone_id == zone_id)
        if event_type:
            query = query.filter(Event.event_type == event_type)
        if status:
            query = query.filter(Event.status == status)
        if severity:
            query = query.filter(Event.severity == severity)
        if start_time:
            query = query.filter(Event.timestamp >= start_time)
        if end_time:
            query = query.filter(Event.timestamp <= end_time)

        query = query.order_by(Event.timestamp.desc())
        query = query.limit(limit).offset(offset)

        return query.all()

    def acknowledge_event(
        self,
        db: Session,
        event_id: str,
        acknowledged_by: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Optional[Event]:
        """Acknowledge an event."""
        event = self.get_event(db, event_id)
        if not event:
            return None

        event.status = "ACKNOWLEDGED"
        event.acknowledged_at = datetime.now()
        event.acknowledged_by = acknowledged_by
        if notes:
            event.notes = notes

        db.commit()
        db.refresh(event)

        logger.info(f"Event {event_id} acknowledged by {acknowledged_by}")
        return event

    def resolve_event(
        self,
        db: Session,
        event_id: str,
        resolved_by: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Optional[Event]:
        """Resolve an event."""
        event = self.get_event(db, event_id)
        if not event:
            return None

        event.status = "RESOLVED"
        event.resolved_at = datetime.now()
        event.resolved_by = resolved_by
        if notes:
            event.notes = notes

        db.commit()
        db.refresh(event)

        logger.info(f"Event {event_id} resolved by {resolved_by}")
        return event

    def mark_false_positive(
        self,
        db: Session,
        event_id: str,
        resolved_by: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Optional[Event]:
        """Mark an event as false positive."""
        event = self.get_event(db, event_id)
        if not event:
            return None

        event.status = "FALSE_POSITIVE"
        event.resolved_at = datetime.now()
        event.resolved_by = resolved_by
        if notes:
            event.notes = notes

        db.commit()
        db.refresh(event)

        logger.info(f"Event {event_id} marked as false positive by {resolved_by}")
        return event

    def get_event_stats(self, db: Session) -> dict:
        """Get event statistics."""
        total = db.query(Event).count()
        new = db.query(Event).filter(Event.status == "NEW").count()
        acknowledged = db.query(Event).filter(Event.status == "ACKNOWLEDGED").count()
        resolved = db.query(Event).filter(Event.status == "RESOLVED").count()
        false_positive = db.query(Event).filter(Event.status == "FALSE_POSITIVE").count()

        return {
            "total": total,
            "new": new,
            "acknowledged": acknowledged,
            "resolved": resolved,
            "false_positive": false_positive
        }
