# Requirements Specification

## Functional Requirements

### FR-01: IP CCTV / RTSP Ingestion

**Priority:** Critical

**Description:**
The system must accept IP camera RTSP streams and support multiple cameras architecturally.

**Acceptance Criteria:**
- [x] Accept RTSP stream URLs as input
- [x] Support local video files for development
- [x] Automatic reconnection on stream failure
- [x] Camera status monitoring (online/offline)
- [x] Configurable via environment variables
- [x] Camera metadata storage (id, name, location, status, last_seen)

### FR-02: Human and Vehicle Detection

**Priority:** Critical

**Description:**
Detect humans and vehicles using a pretrained object detection model.

**Acceptance Criteria:**
- [x] Detect persons with configurable confidence threshold
- [x] Detect vehicles (car, motorcycle, bus, truck)
- [x] Provide structured detection data (class, confidence, bbox, timestamp, camera_id)
- [x] Configurable model selection
- [x] Replaceable detection backend (YOLO abstraction)

### FR-03: Object Tracking

**Priority:** Critical

**Description:**
Implement multi-object tracking to maintain identities across frames.

**Acceptance Criteria:**
- [x] Maintain unique tracking IDs for each object
- [x] Track persons and vehicles
- [x] Maintain trajectory history
- [x] Handle multiple simultaneous objects
- [x] Replaceable tracking backend (ByteTrack abstraction)

### FR-04: Virtual Zones

**Priority:** Critical

**Description:**
Support configurable surveillance zones with polygon boundaries.

**Acceptance Criteria:**
- [x] Polygon-based zone definition
- [x] Multiple zones per camera
- [x] Zone types (restricted, fence, safe)
- [x] Zone configuration via API and YAML
- [x] Point-in-polygon detection

### FR-05: Intrusion Detection

**Priority:** Critical

**Description:**
Detect when tracked objects enter restricted zones.

**Acceptance Criteria:**
- [x] Real-time zone boundary checking
- [x] Detect outside→inside transitions
- [x] Generate intrusion events
- [x] Configurable rules per zone/object type
- [x] Time-based rule activation
- [x] Event deduplication

### FR-06: Event Engine

**Priority:** Critical

**Description:**
Generate, store, and manage security events.

**Acceptance Criteria:**
- [x] Structured event model
- [x] Unique event IDs
- [x] Event states (NEW, ACKNOWLEDGED, RESOLVED, FALSE_POSITIVE)
- [x] Persistent storage in database
- [x] Event filtering and search
- [x] Event statistics

### FR-07: Evidence Capture

**Priority:** High

**Description:**
Capture evidence for intrusion events.

**Acceptance Criteria:**
- [x] Snapshot capture at event time
- [x] Store snapshot path with event
- [x] Evidence directory management

### FR-08: Real-Time Alerts

**Priority:** Critical

**Description:**
Deliver real-time alerts to the dashboard.

**Acceptance Criteria:**
- [x] WebSocket-based alerts
- [x] Event broadcast to all connected clients
- [x] Alert acknowledgment capability

### FR-09: Web Dashboard

**Priority:** Critical

**Description:**
Provide a functional web dashboard for operators.

**Acceptance Criteria:**
- [x] Camera view with live video
- [x] Detection overlay (bounding boxes, tracking IDs)
- [x] Active alerts panel
- [x] Event history with filtering
- [x] Camera status display
- [x] Event details view
- [x] Zone management interface

### FR-10: Camera Health Monitoring

**Priority:** High

**Description:**
Monitor camera connectivity and health.

**Acceptance Criteria:**
- [x] Detect stream disconnection
- [x] Automatic reconnection attempts
- [x] Last frame timestamp tracking
- [x] Camera status display on dashboard

---

## Non-Functional Requirements

### NFR-01: Performance

**Priority:** High

**Target Metrics:**
- Frame processing: 15-30 FPS on standard hardware
- End-to-end alert latency: < 2 seconds
- Support for 1-4 cameras on single machine

**Implementation:**
- Configurable frame sampling
- Configurable inference resolution
- Efficient frame buffer management

### NFR-02: Scalability

**Priority:** Medium

**Architecture Requirements:**
- Support multiple cameras (architecture-ready)
- Modular service design
- Database-backed persistence

### NFR-03: Reliability

**Priority:** High

**Requirements:**
- Automatic stream reconnection
- Graceful degradation on errors
- Persistent event storage
- Error logging

### NFR-04: Security

**Priority:** Medium

**Requirements:**
- Environment-based configuration (no hardcoded secrets)
- API input validation
- Parameterized database queries
- CORS configuration

### NFR-05: Maintainability

**Priority:** High

**Requirements:**
- Modular architecture
- Clean service interfaces
- Comprehensive documentation
- Configuration-driven behavior

### NFR-06: Extensibility

**Priority:** High

**Requirements:**
- Tier 2 feature support (ANPR, FRS, etc.)
- Pluggable detection/tracking backends
- Service abstraction interfaces

---

## Technical Requirements

### TR-01: Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.11, FastAPI |
| Detection | Ultralytics YOLOv8 |
| Tracking | ByteTrack |
| Frontend | React, TypeScript, TailwindCSS |
| Database | PostgreSQL / SQLite |
| Real-time | WebSocket |
| Deployment | Docker |

### TR-02: Model Requirements

- Pretrained YOLOv8 model (no training required for Tier 1)
- Support for CPU and GPU inference
- Configurable confidence threshold
- Target classes: person, car, motorcycle, bus, truck, bicycle

### TR-03: Database Schema

Required tables:
- `cameras` - Camera configurations
- `zones` - Virtual zone definitions
- `rules` - Intrusion detection rules
- `events` - Security event records

### TR-04: API Requirements

RESTful API with:
- Camera CRUD operations
- Zone CRUD operations
- Event querying and management
- Health check endpoints
- WebSocket endpoints for real-time updates

---

## Constraints

### C-01: Hardware
- Tier 1 should run on a single reasonably capable machine
- No dedicated hardware required (AI cameras, ANPR, FRS hardware)

### C-02: Data
- No large dataset creation initially
- Use representative CCTV footage for evaluation

### C-03: Scope
- Tier 1 MVP only (no ANPR, FRS, advanced analytics)
- Single camera for initial development

---

## Assumptions

1. IP cameras provide RTSP streams
2. Cameras are on the same network as the IBVAP server
3. Operators have basic computer literacy
4. Network bandwidth is sufficient for video streams
5. Power backup is available for cameras and server
