"""
Event API endpoints.
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.event import Event
from app.schemas.event import EventResponse, EventAcknowledge, EventResolve

router = APIRouter()


@router.get("/", response_model=List[EventResponse])
def get_events(
    camera_id: Optional[str] = None,
    zone_id: Optional[str] = None,
    event_type: Optional[str] = None,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get events with optional filters."""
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


@router.get("/stats")
def get_event_stats(db: Session = Depends(get_db)):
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


@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific event by ID."""
    event = db.query(Event).filter(Event.event_id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event {event_id} not found"
        )
    return event


@router.post("/{event_id}/acknowledge", response_model=EventResponse)
def acknowledge_event(
    event_id: str,
    ack_data: EventAcknowledge,
    db: Session = Depends(get_db)
):
    """Acknowledge an event."""
    event = db.query(Event).filter(Event.event_id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event {event_id} not found"
        )

    event.status = "ACKNOWLEDGED"
    event.acknowledged_at = datetime.now()
    event.acknowledged_by = ack_data.acknowledged_by
    if ack_data.notes:
        event.notes = ack_data.notes

    db.commit()
    db.refresh(event)

    return event


@router.post("/{event_id}/resolve", response_model=EventResponse)
def resolve_event(
    event_id: str,
    resolve_data: EventResolve,
    db: Session = Depends(get_db)
):
    """Resolve an event."""
    event = db.query(Event).filter(Event.event_id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event {event_id} not found"
        )

    event.status = "RESOLVED"
    event.resolved_at = datetime.now()
    event.resolved_by = resolve_data.resolved_by
    if resolve_data.notes:
        event.notes = resolve_data.notes

    db.commit()
    db.refresh(event)

    return event


@router.post("/{event_id}/false-positive", response_model=EventResponse)
def mark_false_positive(
    event_id: str,
    resolve_data: EventResolve,
    db: Session = Depends(get_db)
):
    """Mark an event as false positive."""
    event = db.query(Event).filter(Event.event_id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event {event_id} not found"
        )

    event.status = "FALSE_POSITIVE"
    event.resolved_at = datetime.now()
    event.resolved_by = resolve_data.resolved_by
    if resolve_data.notes:
        event.notes = resolve_data.notes

    db.commit()
    db.refresh(event)

    return event
