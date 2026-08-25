"""
Health check API endpoints.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter()


@router.get("/health")
def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "service": "IBVAP API",
        "version": "1.0.0"
    }


@router.get("/health/db")
def health_check_db(db: Session = Depends(get_db)):
    """Database health check."""
    try:
        # Execute a simple query
        db.execute("SELECT 1")
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }


@router.get("/health/detailed")
def health_check_detailed(db: Session = Depends(get_db)):
    """Detailed system health check."""
    health_status = {
        "status": "healthy",
        "components": {}
    }

    # Check database
    try:
        db.execute("SELECT 1")
        health_status["components"]["database"] = "connected"
    except Exception as e:
        health_status["components"]["database"] = f"error: {str(e)}"
        health_status["status"] = "unhealthy"

    # Check detection model (lazy check)
    try:
        from app.services.detection.detector import YOLO_AVAILABLE
        health_status["components"]["detection_model"] = "available" if YOLO_AVAILABLE else "unavailable"
    except:
        health_status["components"]["detection_model"] = "not_loaded"

    return health_status
