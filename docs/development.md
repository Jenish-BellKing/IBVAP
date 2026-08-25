# Development Guide

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Git
- (Optional) PostgreSQL 15+
- (Optional) Docker & Docker Compose

### Initial Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Jenish-BellKing/IBVAP.git
   cd IBVAP
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

3. **Set up backend**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or: venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   ```

4. **Set up frontend**
   ```bash
   cd ../frontend
   npm install
   ```

## Running the Application

### Development Mode

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Access the dashboard at: http://localhost:5173

### Docker Mode

```bash
docker-compose up --build
```

## Project Structure

```
IBVAP/
├── backend/
│   ├── app/
│   │   ├── api/              # API routes
│   │   │   └── v1/
│   │   │       └── endpoints/  # Camera, Zone, Event endpoints
│   │   ├── core/             # Configuration, database
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Business logic
│   │   │   ├── detection/    # YOLO detection
│   │   │   ├── tracking/     # ByteTrack
│   │   │   ├── zones/        # Zone management
│   │   │   ├── rules/        # Rule engine
│   │   │   ├── events/       # Event management
│   │   │   └── alerts/       # WebSocket alerts
│   │   └── main.py           # FastAPI application
│   ├── tests/                # Test files
│   └── requirements.txt      # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/            # Page components
│   │   ├── services/         # API and WebSocket clients
│   │   ├── types/            # TypeScript types
│   │   └── main.tsx          # Entry point
│   └── package.json
├── configs/                  # Configuration files
├── docs/                     # Documentation
├── test-data/               # Test videos
├── docker-compose.yml
└── README.md
```

## Key Files

### Backend

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI application entry point |
| `app/core/config.py` | Settings and configuration |
| `app/core/database.py` | Database connection |
| `app/services/video/ingestion.py` | RTSP stream handling |
| `app/services/detection/detector.py` | YOLO detection |
| `app/services/tracking/tracker.py` | ByteTrack implementation |
| `app/services/zones/geometry.py` | Zone calculations |

### Frontend

| File | Purpose |
|------|---------|
| `src/main.tsx` | React entry point |
| `src/App.tsx` | Main app component |
| `src/services/api.ts` | API client |
| `src/services/websocket.ts` | WebSocket client |
| `src/pages/Dashboard.tsx` | Main dashboard |
| `src/pages/Alerts.tsx` | Active alerts view |

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./ibvap.db` | Database connection |
| `VIDEO_SOURCE` | `./test-data/videos/sample.mp4` | Video source URL/path |
| `MODEL_NAME` | `yolov8n.pt` | YOLO model variant |
| `CONFIDENCE_THRESHOLD` | `0.5` | Detection confidence |
| `INFERENCE_DEVICE` | `cpu` | cpu or cuda |
| `TRACKING_ENABLED` | `true` | Enable tracking |
| `DEBUG` | `true` | Debug mode |

### Zones Configuration

Zones can be configured via:

1. **YAML file** (`configs/zones.yaml`)
2. **API** (`POST /api/v1/zones`)

Example YAML:
```yaml
zones:
  - id: Z001
    name: Northern Boundary
    camera_id: CAM-001
    type: restricted
    polygon:
      - [100, 100]
      - [500, 100]
      - [500, 400]
      - [100, 400]
```

## Testing

### Run Backend Tests

```bash
cd backend
pytest
pytest --cov=app tests/  # With coverage
```

### Test Categories

- **Unit Tests**: Zone geometry, rule evaluation
- **Integration Tests**: API endpoints, database
- **E2E Tests**: Full pipeline testing

### Manual Testing

1. Start the application
2. Open dashboard at http://localhost:5173
3. Add a camera via the Cameras page
4. Create a zone via the Zones page
5. Play a test video with objects crossing zones
6. Verify alerts appear on the dashboard

## Debugging

### Backend Logs

```bash
# Check application logs
tail -f logs/app.log

# Enable debug logging
LOG_LEVEL=DEBUG uvicorn app.main:app --reload
```

### Frontend Debugging

```bash
# Open browser console
F12 → Console

# Check WebSocket connection
F12 → Network → WS
```

### Common Issues

**1. Model not downloading**

YOLOv8 models download automatically on first run. If this fails:
```bash
# Download manually
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
mv yolov8n.pt backend/
```

**2. Camera connection fails**

Check:
- RTSP URL is correct
- Network connectivity
- Camera credentials
- Firewall settings

**3. Database errors**

```bash
# Reset database
rm ibvap.db
# Restart application
```

## Adding New Features

### Adding a New API Endpoint

1. Create endpoint file in `backend/app/api/v1/endpoints/`
2. Add route in `backend/app/api/v1/router.py`
3. Update API documentation

### Adding a New Service

1. Create service directory in `backend/app/services/`
2. Implement service class
3. Add to main.py pipeline if needed

### Adding a New Page

1. Create page in `frontend/src/pages/`
2. Add route in `frontend/src/App.tsx`
3. Add navigation in `frontend/src/components/Sidebar.tsx`

## Code Style

### Python

- Follow PEP 8
- Use type hints
- Docstrings for classes and functions
- Maximum line length: 100 characters

### TypeScript

- Use functional components
- Type all props and state
- Use async/await for async operations

## Git Workflow

```bash
# Create feature branch
git checkout -b feature/my-feature

# Make changes and commit
git add .
git commit -m "feat: add my feature"

# Push to GitHub
git push origin feature/my-feature

# Create PR via GitHub
```

## Deployment

See [Deployment Guide](./deployment.md) for production deployment.
