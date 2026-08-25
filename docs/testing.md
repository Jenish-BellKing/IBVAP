# Testing Guide

## Overview

This document describes the testing strategy and procedures for IBVAP.

## Test Categories

### 1. Unit Tests

Test individual components in isolation.

**Location:** `backend/tests/`

**Run unit tests:**
```bash
cd backend
pytest
```

**Coverage:**
```bash
pytest --cov=app tests/
```

#### Unit Test Coverage

| Module | Tests | Description |
|--------|-------|-------------|
| `test_zones.py` | Zone geometry | Point-in-polygon, line intersection |
| `test_events.py` | Rule engine, event manager | Rule evaluation, event deduplication |

### 2. Integration Tests

Test component interactions.

**API Integration Tests:**
```bash
pytest tests/test_api.py -v
```

**Coverage:**
- API endpoint functionality
- Database operations
- Request/response validation

### 3. End-to-End Tests

Full pipeline testing with sample video.

```bash
# 1. Start the backend
cd backend
uvicorn app.main:app --reload

# 2. Run test video
# Place sample video in test-data/videos/sample.mp4
# The system should automatically process it

# 3. Verify in dashboard
# Open http://localhost:5173
# Check for detections, tracking, and events
```

## Test Data

### Sample Video Requirements

For testing, use videos that contain:
- Clear person movement
- Vehicle movement
- Objects crossing defined zones
- Various lighting conditions
- Multiple objects simultaneously

### Creating Test Scenarios

```bash
# Place test videos
mkdir -p test-data/videos
cp your-test-video.mp4 test-data/videos/sample.mp4

# Configure .env
VIDEO_SOURCE=./test-data/videos/sample.mp4
```

## Testing Zone Detection

### Manual Zone Test

1. Define a test zone:
```yaml
# configs/zones.yaml
zones:
  - id: TEST-ZONE
    name: Test Zone
    camera_id: CAM-001
    type: restricted
    polygon: [[100, 100], [400, 100], [400, 400], [100, 400]]
```

2. Start the system
3. Play video with object crossing the zone
4. Verify alert appears on dashboard

### Geometry Unit Tests

```python
# Test point-in-polygon
from app.services.zones.geometry import point_in_polygon

polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]

# Inside
assert point_in_polygon((50, 50), polygon) == True

# Outside
assert point_in_polygon((150, 50), polygon) == False
```

## Testing Intrusion Detection

### Rule Evaluation Test

```python
from app.services.rules.engine import RuleEngine

engine = RuleEngine()
engine.add_rule({
    "id": "R001",
    "zone_id": "Z001",
    "object_type": "person",
    "severity": "critical",
    "is_active": True
})

# Should match
matched = engine.evaluate("Z001", "person", "CAM-001")
assert matched is not None

# Should not match
matched = engine.evaluate("Z001", "car", "CAM-001")
assert matched is None
```

## Performance Testing

### FPS Measurement

```python
import time
import cv2
from app.services.detection.detector import Detector

detector = Detector()
cap = cv2.VideoCapture("test-data/videos/sample.mp4")

frame_count = 0
start_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    detections = detector.detect(frame)
    frame_count += 1

elapsed = time.time() - start_time
fps = frame_count / elapsed
print(f"FPS: {fps:.2f}")

cap.release()
```

### Latency Measurement

```python
import time

# Measure time from detection to alert
start = time.time()
# ... detection code ...
# ... event creation ...
# ... websocket broadcast ...
end = time.time()

latency = (end - start) * 1000  # ms
print(f"End-to-end latency: {latency:.2f}ms")
```

## Continuous Integration

### GitHub Actions (Example)

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      - name: Run tests
        run: |
          cd backend
          pytest --cov=app tests/
```

## Debugging Failed Tests

### Common Issues

1. **Database errors**
   ```bash
   # Reset test database
   rm ibvap.db
   pytest
   ```

2. **Model download failures**
   ```bash
   # Pre-download model
   python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
   ```

3. **Import errors**
   ```bash
   # Ensure PYTHONPATH is set
   export PYTHONPATH="${PYTHONPATH}:$(pwd)"
   pytest
   ```

### Verbose Output

```bash
pytest -v --tb=long tests/test_zones.py
```

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Test Checklist

Before considering the system ready:

- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] Zone geometry tests pass
- [ ] Rule engine tests pass
- [ ] API endpoints respond correctly
- [ ] Detection works on sample video
- [ ] Tracking maintains object IDs
- [ ] Intrusion events are generated
- [ ] Alerts appear on dashboard
- [ ] Events can be acknowledged/resolved
- [ ] Evidence snapshots are saved
