"""
Camera API endpoints.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.camera import Camera
from app.schemas.camera import CameraCreate, CameraUpdate, CameraResponse

router = APIRouter()


@router.get("/", response_model=List[CameraResponse])
def get_cameras(
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get all cameras."""
    query = db.query(Camera)
    if is_active is not None:
        query = query.filter(Camera.is_active == is_active)
    return query.all()


@router.post("/", response_model=CameraResponse, status_code=status.HTTP_201_CREATED)
def create_camera(
    camera: CameraCreate,
    db: Session = Depends(get_db)
):
    """Create a new camera."""
    # Generate ID if not provided
    camera_id = camera.id or f"CAM-{db.query(Camera).count() + 1:03d}"

    # Check if camera ID exists
    if db.query(Camera).filter(Camera.id == camera_id).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Camera with ID {camera_id} already exists"
        )

    db_camera = Camera(
        id=camera_id,
        name=camera.name,
        location=camera.location,
        stream_url=camera.stream_url,
        status="offline"
    )

    db.add(db_camera)
    db.commit()
    db.refresh(db_camera)

    return db_camera


@router.get("/{camera_id}", response_model=CameraResponse)
def get_camera(
    camera_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific camera by ID."""
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )
    return camera


@router.put("/{camera_id}", response_model=CameraResponse)
def update_camera(
    camera_id: str,
    camera_update: CameraUpdate,
    db: Session = Depends(get_db)
):
    """Update a camera."""
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )

    update_data = camera_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(camera, key, value)

    db.commit()
    db.refresh(camera)

    return camera


@router.delete("/{camera_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_camera(
    camera_id: str,
    db: Session = Depends(get_db)
):
    """Delete a camera."""
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )

    db.delete(camera)
    db.commit()

    return None


@router.get("/{camera_id}/status")
def get_camera_status(
    camera_id: str,
    db: Session = Depends(get_db)
):
    """Get camera status."""
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Camera {camera_id} not found"
        )

    return {
        "camera_id": camera.id,
        "name": camera.name,
        "status": camera.status,
        "last_seen": camera.last_seen,
        "is_active": camera.is_active
    }
