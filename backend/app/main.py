"""
IBVAP - Intelligent Border Video Analytics Platform
Main FastAPI Application
"""
import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db, get_db
from app.api.v1.router import api_router
from app.services.alerts.websocket import manager as ws_manager
from app.services.video.ingestion import VideoIngestion
from app.services.detection.detector import Detector
from app.services.tracking.tracker import ByteTracker
from app.services.zones.manager import ZoneManager
from app.services.rules.engine import RuleEngine
from app.services.events.manager import EventManager

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global services
video_ingestion: VideoIngestion = None
detector: Detector = None
tracker: ByteTracker = None
zone_manager: ZoneManager = None
rule_engine: RuleEngine = None
event_manager: EventManager = None
pipeline_running = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global video_ingestion, detector, tracker, zone_manager, rule_engine, event_manager, pipeline_running

    logger.info("Starting IBVAP...")

    # Initialize database
    init_db()
    logger.info("Database initialized")

    # Initialize services
    db = next(get_db())

    zone_manager = ZoneManager()
    zone_manager.load_zones_from_db(db)

    rule_engine = RuleEngine()
    rule_engine.load_rules_from_db(db)

    event_manager = EventManager()

    # Initialize detector
    try:
        detector = Detector(
            model_name=settings.MODEL_NAME,
            confidence_threshold=settings.CONFIDENCE_THRESHOLD,
            device=settings.INFERENCE_DEVICE
        )
        logger.info("Detector initialized")
    except Exception as e:
        logger.warning(f"Could not initialize detector: {e}")
        detector = None

    # Initialize tracker
    tracker = ByteTracker(
        max_age=settings.TRACKING_MAX_AGE,
        min_hits=settings.TRACKING_MIN_HITS
    )
    logger.info("Tracker initialized")

    # Initialize video ingestion
    video_ingestion = VideoIngestion(
        source=settings.VIDEO_SOURCE,
        camera_id="CAM-001"
    )

    # Start video ingestion
    video_ingestion.start()
    logger.info(f"Video ingestion started: {settings.VIDEO_SOURCE}")

    # Start processing pipeline in background
    pipeline_running = True
    asyncio.create_task(processing_pipeline())

    logger.info("IBVAP started successfully")

    yield

    # Cleanup
    pipeline_running = False
    if video_ingestion:
        video_ingestion.stop()
    logger.info("IBVAP stopped")


# Create FastAPI app
app = FastAPI(
    title="IBVAP - Intelligent Border Video Analytics Platform",
    description="AI-powered video analytics for border surveillance",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


# WebSocket endpoint for real-time alerts
@app.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    """WebSocket endpoint for real-time alerts."""
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle any client messages
            data = await websocket.receive_text()
            # Could handle client commands here if needed
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


# WebSocket endpoint for video stream
@app.websocket("/ws/video")
async def websocket_video(websocket: WebSocket):
    """WebSocket endpoint for live video stream with detections."""
    await websocket.accept()
    try:
        while True:
            # This would stream video frames with overlays
            # For now, just keep connection alive
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass


async def processing_pipeline():
    """Main video processing pipeline."""
    global pipeline_running, video_ingestion, detector, tracker, zone_manager, rule_engine, event_manager

    logger.info("Processing pipeline started")
    db = next(get_db())

    # Track object positions for intrusion detection
    object_zones = {}  # track_id -> set of zone_ids

    while pipeline_running:
        try:
            # Get frame from video ingestion
            frame_data = video_ingestion.get_frame(timeout=1.0)

            if frame_data is None:
                await asyncio.sleep(0.01)
                continue

            frame, frame_id, timestamp = frame_data

            # Run detection
            if detector:
                detections = detector.detect(frame, camera_id="CAM-001")

                # Run tracking
                if settings.TRACKING_ENABLED and tracker:
                    tracks = tracker.update(detections, camera_id="CAM-001")

                    # Check for zone intrusions
                    for track in tracks:
                        track_id = track["track_id"]
                        object_type = track["class_name"]
                        bbox = track["bbox"]

                        # Check which zones the object is in
                        zones_in = zone_manager.check_object_in_zones(
                            bbox=bbox,
                            camera_id="CAM-001",
                            use_bottom_center=True
                        )

                        # Initialize zone tracking for this object
                        if track_id not in object_zones:
                            object_zones[track_id] = set()

                        # Check for new intrusions
                        for zone_id in zones_in:
                            if zone_id not in object_zones[track_id]:
                                # New intrusion detected
                                object_zones[track_id].add(zone_id)

                                # Evaluate rules
                                matched_rule = rule_engine.evaluate(
                                    zone_id=zone_id,
                                    object_type=object_type,
                                    camera_id="CAM-001"
                                )

                                if matched_rule:
                                    # Create event
                                    event = event_manager.create_event(
                                        db=db,
                                        event_type="INTRUSION",
                                        camera_id="CAM-001",
                                        zone_id=zone_id,
                                        object_type=object_type,
                                        tracking_id=track_id,
                                        confidence=track["confidence"],
                                        severity=matched_rule.get("severity", "medium"),
                                        snapshot=frame,
                                        metadata={
                                            "rule_id": matched_rule.get("id"),
                                            "bbox": bbox
                                        }
                                    )

                                    if event:
                                        # Broadcast alert
                                        await ws_manager.broadcast_event({
                                            "event_id": event.event_id,
                                            "event_type": event.event_type,
                                            "camera_id": event.camera_id,
                                            "zone_id": event.zone_id,
                                            "object_type": event.object_type,
                                            "tracking_id": event.tracking_id,
                                            "confidence": event.confidence,
                                            "severity": event.severity,
                                            "timestamp": event.timestamp.isoformat()
                                        })

                        # Remove zones that object has left
                        object_zones[track_id] = set(zones_in)

                    # Broadcast tracking results
                    await ws_manager.broadcast_tracking(
                        camera_id="CAM-001",
                        tracks=tracks,
                        frame_id=frame_id
                    )

            await asyncio.sleep(0.01)

        except Exception as e:
            logger.error(f"Error in processing pipeline: {e}")
            await asyncio.sleep(1)

    logger.info("Processing pipeline stopped")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
