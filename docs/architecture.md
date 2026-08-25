# IBVAP Architecture

## System Overview

IBVAP (Intelligent Border Video Analytics Platform) is a software-defined AI video analytics platform designed to transform existing IP-based CCTV cameras into an intelligent surveillance system.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        IBVAP System                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   Frontend   │    │   Backend    │    │   Database   │      │
│  │   (React)    │◄──►│   (FastAPI)  │◄──►│ (PostgreSQL) │      │
│  │   :5173      │    │   :8000      │    │   :5432      │      │
│  └──────────────┘    └──────┬───────┘    └──────────────┘      │
│                             │                                    │
│                             ▼                                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                 Processing Pipeline                      │   │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐    │   │
│  │  │  Video  │─►│Detector │─►│Tracker  │─►│  Zone   │    │   │
│  │  │Ingestion│  │ (YOLO)  │  │(ByteTrk)│  │ Engine  │    │   │
│  │  └─────────┘  └─────────┘  └─────────┘  └────┬────┘    │   │
│  │                                               │         │   │
│  │                                               ▼         │   │
│  │                                        ┌─────────┐     │   │
│  │                                        │  Event  │     │   │
│  │                                        │ Engine  │     │   │
│  │                                        └────┬────┘     │   │
│  │                                             │          │   │
│  └─────────────────────────────────────────────┼──────────┘   │
│                                                │              │
│                                                ▼              │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                    Alert System                          │ │
│  │           (WebSocket Real-Time Notifications)            │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────┐
│   IP CCTV       │
│   (RTSP)        │
└────────┬────────┘
         │
         ▼
    Video Ingestion
```

## Core Components

### 1. Video Ingestion Service

**Location:** `backend/app/services/video/ingestion.py`

**Responsibilities:**
- Connect to RTSP streams or local video files
- Handle automatic reconnection on stream failure
- Buffer frames for processing
- Maintain camera health status

**Key Features:**
- Thread-based frame capture
- Automatic reconnection with configurable delay
- Frame queue with overflow handling
- Camera status monitoring

### 2. Detection Service

**Location:** `backend/app/services/detection/detector.py`

**Responsibilities:**
- Run YOLO inference on video frames
- Filter detections by class and confidence
- Provide bounding box annotations

**Target Classes:**
- Person
- Car
- Motorcycle
- Bus
- Truck
- Bicycle

**Model Options:**
- YOLOv8n (nano - fastest, least accurate)
- YOLOv8s (small)
- YOLOv8m (medium)
- YOLOv8l (large)
- YOLOv8x (extra large - most accurate, slowest)

### 3. Tracking Service

**Location:** `backend/app/services/tracking/tracker.py`

**Responsibilities:**
- Maintain object identities across frames
- Handle occlusions and re-entries
- Track trajectories

**Algorithm:** ByteTrack

**Key Features:**
- Kalman filter for motion prediction
- IoU-based association
- Track lifecycle management (age, hits)
- Trajectory history

### 4. Zone Management

**Location:** `backend/app/services/zones/`

**Responsibilities:**
- Load and manage zone configurations
- Point-in-polygon detection
- Line crossing detection

**Zone Types:**
- `restricted` - Entry triggers alert
- `fence` - Line crossing triggers alert
- `safe` - Safe area (no alerts)

**Geometry Functions:**
- Point-in-polygon (ray casting)
- Line segment intersection
- Bounding box calculations

### 5. Rule Engine

**Location:** `backend/app/services/rules/engine.py`

**Responsibilities:**
- Load and evaluate intrusion rules
- Time-based rule activation
- Severity classification

**Rule Properties:**
- Zone association
- Object type filter
- Active time range
- Severity level
- Action type

### 6. Event Manager

**Location:** `backend/app/services/events/manager.py`

**Responsibilities:**
- Create and store intrusion events
- Capture evidence snapshots
- Manage event lifecycle
- Event deduplication

**Event States:**
- `NEW` - Unacknowledged alert
- `ACKNOWLEDGED` - Operator has seen it
- `RESOLVED` - Issue addressed
- `FALSE_POSITIVE` - Incorrect detection

### 7. Alert System

**Location:** `backend/app/services/alerts/websocket.py`

**Responsibilities:**
- Manage WebSocket connections
- Broadcast real-time alerts
- Stream detection/tracking updates

**Message Types:**
- `EVENT` - New intrusion event
- `DETECTION` - Detection results
- `TRACKING` - Tracking updates
- `CAMERA_STATUS` - Camera health

## Database Schema

### Tables

```sql
-- Cameras
CREATE TABLE cameras (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    location VARCHAR(500),
    stream_url VARCHAR(1000) NOT NULL,
    status VARCHAR(20) DEFAULT 'offline',
    last_seen TIMESTAMP,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Zones
CREATE TABLE zones (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    camera_id VARCHAR(50) REFERENCES cameras(id),
    zone_type VARCHAR(50) DEFAULT 'restricted',
    polygon_json TEXT NOT NULL,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Rules
CREATE TABLE rules (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    zone_id VARCHAR(50) REFERENCES zones(id),
    object_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) DEFAULT 'medium',
    time_start TIME,
    time_end TIME,
    action VARCHAR(50) DEFAULT 'alert',
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Events
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    event_id VARCHAR(50) UNIQUE NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    camera_id VARCHAR(50) REFERENCES cameras(id),
    zone_id VARCHAR(50) REFERENCES zones(id),
    object_type VARCHAR(50) NOT NULL,
    tracking_id VARCHAR(50),
    confidence FLOAT,
    severity VARCHAR(20) DEFAULT 'medium',
    status VARCHAR(20) DEFAULT 'NEW',
    snapshot_path VARCHAR(500),
    clip_path VARCHAR(500),
    metadata_json TEXT,
    timestamp TIMESTAMP DEFAULT NOW(),
    acknowledged_at TIMESTAMP,
    acknowledged_by VARCHAR(100),
    resolved_at TIMESTAMP,
    resolved_by VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

## API Endpoints

### Cameras
- `GET /api/v1/cameras` - List all cameras
- `POST /api/v1/cameras` - Create camera
- `GET /api/v1/cameras/{id}` - Get camera details
- `PUT /api/v1/cameras/{id}` - Update camera
- `DELETE /api/v1/cameras/{id}` - Delete camera
- `GET /api/v1/cameras/{id}/status` - Get camera status

### Zones
- `GET /api/v1/zones` - List all zones
- `POST /api/v1/zones` - Create zone
- `GET /api/v1/zones/{id}` - Get zone details
- `PUT /api/v1/zones/{id}` - Update zone
- `DELETE /api/v1/zones/{id}` - Delete zone

### Events
- `GET /api/v1/events` - List events (with filters)
- `GET /api/v1/events/stats` - Event statistics
- `GET /api/v1/events/{id}` - Get event details
- `POST /api/v1/events/{id}/acknowledge` - Acknowledge event
- `POST /api/v1/events/{id}/resolve` - Resolve event
- `POST /api/v1/events/{id}/false-positive` - Mark as false positive

### Health
- `GET /health` - Basic health check
- `GET /health/db` - Database health
- `GET /health/detailed` - Detailed system status

### WebSocket
- `WS /ws/alerts` - Real-time alerts
- `WS /ws/video` - Live video stream

## Data Flow

### Intrusion Detection Pipeline

```
1. Video Frame Captured
   ↓
2. Object Detection (YOLO)
   ↓
3. Object Tracking (ByteTrack)
   ↓
4. Zone Check (Point-in-Polygon)
   ↓
5. Rule Evaluation
   ↓
6. Event Creation (if intrusion)
   ↓
7. Evidence Capture
   ↓
8. Database Persistence
   ↓
9. WebSocket Alert
   ↓
10. Dashboard Display
```

## Extensibility Points

### Tier 2 Modules (Future)

The architecture is designed to support:

1. **ANPR Service** - License plate recognition
2. **Face Recognition Service** - Identity verification
3. **Behavior Analysis Service** - Suspicious activity detection
4. **Multi-Camera Tracking** - Cross-camera identity

### Service Interface Pattern

```python
class DetectionService(ABC):
    @abstractmethod
    def detect(self, frame: np.ndarray) -> List[DetectionResult]:
        pass

class RecognitionService(ABC):
    @abstractmethod
    def recognize(self, detection: DetectionResult) -> RecognitionResult:
        pass
```

## Deployment

### Development
```bash
# Backend
cd backend && uvicorn app.main:app --reload

# Frontend
cd frontend && npm run dev
```

### Docker
```bash
docker-compose up --build
```

### Production Considerations
- Use PostgreSQL for database
- Enable GPU inference if available
- Configure proper CORS origins
- Set up log aggregation
- Implement authentication/authorization
- Use HTTPS for all communications
