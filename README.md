# IBVAP — Intelligent Border Video Analytics Platform

## Overview

IBVAP (Intelligent Border Video Analytics Platform) is a software-defined AI video analytics platform designed to transform existing IP-based CCTV cameras into an intelligent surveillance system. The system performs real-time detection, tracking, and intrusion analysis without requiring dedicated AI cameras, ANPR hardware, or facial recognition hardware.

## Tier 1 MVP Scope

The Tier 1 MVP demonstrates a complete intelligent surveillance pipeline:

```
Existing IP CCTV
      ↓
RTSP Video Ingestion
      ↓
Frame Processing
      ↓
Human / Vehicle Detection
      ↓
Object Tracking
      ↓
Virtual Fence / Restricted Zone
      ↓
Intrusion Detection
      ↓
Event Generation
      ↓
Real-Time Alert
      ↓
Evidence / Event Logging
      ↓
Web Dashboard
```

### Core Features

- **RTSP Video Ingestion**: Accept IP camera streams with automatic reconnection
- **Object Detection**: Detect persons and vehicles using pretrained YOLO models
- **Multi-Object Tracking**: Maintain object identities across frames
- **Virtual Zones**: Configure restricted areas and virtual fences
- **Intrusion Detection**: Rule-based detection of zone violations
- **Event Engine**: Generate, store, and manage security events
- **Evidence Capture**: Capture snapshots and clips of intrusion events
- **Real-Time Alerts**: WebSocket-based alerts to the dashboard
- **Web Dashboard**: Live video view, alerts, event history, and camera status

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.11, FastAPI |
| Computer Vision | OpenCV, PyTorch, Ultralytics YOLOv8 |
| Tracking | ByteTrack |
| Frontend | React, TypeScript, TailwindCSS |
| Database | PostgreSQL (SQLite for development) |
| Real-time | WebSocket |
| Deployment | Docker / Docker Compose |

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (optional for development)
- Git
- Docker & Docker Compose (for containerized deployment)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Jenish-BellKing/IBVAP.git
cd IBVAP
```

### 2. Environment Configuration

```bash
cp .env.example .env
```

Edit `.env` with your configuration:
- Set `VIDEO_SOURCE` to your RTSP stream URL or local video file
- Configure `DATABASE_URL` for PostgreSQL or use SQLite
- Adjust `CONFIDENCE_THRESHOLD` as needed

### 3. Backend Setup

```bash
cd backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Database Initialization

```bash
# The database will be initialized automatically on first run
# Or manually run migrations:
alembic upgrade head
```

### 5. Frontend Setup

```bash
cd frontend
npm install
```

## Running the Application

### Development Mode

#### Start the Backend

```bash
cd backend
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Start the Frontend

```bash
cd frontend
npm run dev
```

Access the dashboard at `http://localhost:5173`

### Docker Deployment

```bash
docker-compose up --build
```

## Connecting an IP Camera

1. Set your camera's RTSP URL in `.env`:
   ```
   VIDEO_SOURCE=rtsp://username:password@camera-ip:554/stream
   ```

2. Restart the backend service

3. The camera will appear in the dashboard with live video feed

## Using a Sample Video

For development without a physical camera:

1. Place a video file in `test-data/videos/sample.mp4`
2. Set in `.env`:
   ```
   VIDEO_SOURCE=./test-data/videos/sample.mp4
   ```

## Creating Virtual Zones

### Via Configuration

Edit `configs/zones.yaml`:

```yaml
zones:
  - id: Z001
    name: Northern Boundary
    camera_id: CAM-001
    type: restricted
    polygon:
      - [100, 100]
      - [300, 100]
      - [300, 400]
      - [100, 400]
```

### Via Dashboard

1. Open the dashboard
2. Navigate to Zones
3. Click "Add Zone"
4. Draw the polygon on the camera view
5. Configure zone settings

## Testing Intrusion Detection

1. Configure a restricted zone
2. Ensure detection and tracking are running
3. When a person or vehicle enters the zone:
   - An intrusion event is generated
   - A real-time alert appears on the dashboard
   - Evidence is captured automatically
   - The event is logged in the database

## Running Tests

```bash
cd backend
pytest

# With coverage
pytest --cov=app tests/
```

## Project Structure

```
IBVAP/
├── backend/
│   ├── app/
│   │   ├── api/              # API routes
│   │   ├── core/             # Configuration, security
│   │   ├── models/           # Database models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Business logic
│   │   │   ├── video/        # Video ingestion
│   │   │   ├── detection/    # Object detection
│   │   │   ├── tracking/     # Object tracking
│   │   │   ├── zones/        # Zone management
│   │   │   ├── rules/        # Rule engine
│   │   │   ├── events/       # Event management
│   │   │   └── alerts/       # Alert system
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   └── types/
│   └── package.json
├── configs/                   # Configuration files
├── test-data/                # Test videos, samples
├── scripts/                  # Utility scripts
├── docs/                     # Documentation
├── docker/                   # Docker configurations
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## Known Limitations (Tier 1)

- Single camera support in MVP (architecture supports multiple)
- Basic zone editing (visual editor in dashboard)
- Snapshot evidence only (video clips planned)
- No authentication in initial MVP
- CPU inference by default (GPU optional)

## Future Tier 2 Roadmap

- [ ] Automatic Number Plate Recognition (ANPR)
- [ ] Facial Recognition System
- [ ] Night-time analytics enhancement
- [ ] Suspicious activity detection
- [ ] Abandoned object detection
- [ ] Vehicle and face watchlists
- [ ] Cross-camera tracking
- [ ] Edge inference deployment
- [ ] Multi-BOP federation
- [ ] Central command integration

## Documentation

- [Architecture](docs/architecture.md)
- [Requirements](docs/requirements.md)
- [API Reference](docs/api.md)
- [Development Guide](docs/development.md)
- [Testing Guide](docs/testing.md)
- [Roadmap](docs/roadmap.md)

## License

This project is proprietary and confidential.

## Contributing

This is an internal project for the Smart India Hackathon. Contributing guidelines will be established post-MVP.
