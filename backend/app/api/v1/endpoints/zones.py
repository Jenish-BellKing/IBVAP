"""
Zone API endpoints.
"""
from typing import List
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.zone import Zone
from app.schemas.zone import ZoneCreate, ZoneUpdate, ZoneResponse

router = APIRouter()


@router.get("/", response_model=List[ZoneResponse])
def get_zones(
    camera_id: str = None,
    db: Session = Depends(get_db)
):
    """Get all zones, optionally filtered by camera."""
    query = db.query(Zone).filter(Zone.is_active == 1)
    if camera_id:
        query = query.filter(Zone.camera_id == camera_id)
    return query.all()


@router.post("/", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone(
    zone: ZoneCreate,
    db: Session = Depends(get_db)
):
    """Create a new zone."""
    # Generate ID if not provided
    zone_id = zone.id or f"Z{db.query(Zone).count() + 1:03d}"

    # Check if zone ID exists
    if db.query(Zone).filter(Zone.id == zone_id).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Zone with ID {zone_id} already exists"
        )

    db_zone = Zone(
        id=zone_id,
        name=zone.name,
        camera_id=zone.camera_id,
        zone_type=zone.zone_type,
        polygon_json=json.dumps(zone.polygon)
    )

    db.add(db_zone)
    db.commit()
    db.refresh(db_zone)

    return db_zone


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(
    zone_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific zone by ID."""
    zone = db.query(Zone).filter(Zone.id == zone_id).first()
    if not zone:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Zone {zone_id} not found"
        )
    return zone


@router.put("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: str,
    zone_update: ZoneUpdate,
    db: Session = Depends(get_db)
):
    """Update a zone."""
    zone = db.query(Zone).filter(Zone.id == zone_id).first()
    if not zone:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Zone {zone_id} not found"
        )

    update_data = zone_update.model_dump(exclude_unset=True)

    if "polygon" in update_data:
        update_data["polygon_json"] = json.dumps(update_data.pop("polygon"))

    for key, value in update_data.items():
        setattr(zone, key, value)

    db.commit()
    db.refresh(zone)

    return zone


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(
    zone_id: str,
    db: Session = Depends(get_db)
):
    """Delete a zone."""
    zone = db.query(Zone).filter(Zone.id == zone_id).first()
    if not zone:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Zone {zone_id} not found"
        )

    db.delete(zone)
    db.commit()

    return None
