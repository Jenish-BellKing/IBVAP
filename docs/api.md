# API Reference

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Tier 1 MVP does not implement authentication. Production deployment requires adding authentication headers.

---

## Cameras

### List Cameras

**GET** `/cameras`

List all configured cameras.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| is_active | boolean | Filter by active status |

**Response:**
```json
[
  {
    "id": "CAM-001",
    "name": "Main Gate Camera",
    "location": "Northern Boundary",
    "stream_url": "rtsp://...",
    "status": "online",
    "last_seen": "2024-08-25T10:30:00",
    "is_active": true,
    "created_at": "2024-08-01T00:00:00",
    "updated_at": "2024-08-25T10:30:00"
  }
]
```

### Create Camera

**POST** `/cameras`

Create a new camera configuration.

**Request Body:**
```json
{
  "name": "Main Gate Camera",
  "location": "Northern Boundary",
  "stream_url": "rtsp://username:password@192.168.1.100:554/stream"
}
```

**Response:** `201 Created`

### Get Camera

**GET** `/cameras/{camera_id}`

Get details for a specific camera.

### Update Camera

**PUT** `/cameras/{camera_id}`

Update camera configuration.

**Request Body:**
```json
{
  "name": "Updated Camera Name",
  "location": "New Location",
  "is_active": true
}
```

### Delete Camera

**DELETE** `/cameras/{camera_id}`

Delete a camera configuration.

**Response:** `204 No Content`

### Get Camera Status

**GET** `/cameras/{camera_id}/status`

Get current status of a camera.

**Response:**
```json
{
  "camera_id": "CAM-001",
  "name": "Main Gate Camera",
  "status": "online",
  "last_seen": "2024-08-25T10:30:00",
  "is_active": true
}
```

---

## Zones

### List Zones

**GET** `/zones`

List all configured zones.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| camera_id | string | Filter by camera |

**Response:**
```json
[
  {
    "id": "Z001",
    "name": "Northern Boundary",
    "camera_id": "CAM-001",
    "zone_type": "restricted",
    "polygon": [[100, 100], [500, 100], [500, 400], [100, 400]],
    "is_active": true,
    "created_at": "2024-08-01T00:00:00",
    "updated_at": "2024-08-01T00:00:00"
  }
]
```

### Create Zone

**POST** `/zones`

Create a new surveillance zone.

**Request Body:**
```json
{
  "name": "Restricted Area",
  "camera_id": "CAM-001",
  "zone_type": "restricted",
  "polygon": [[100, 100], [300, 100], [300, 400], [100, 400]]
}
```

### Get Zone

**GET** `/zones/{zone_id}`

Get details for a specific zone.

### Update Zone

**PUT** `/zones/{zone_id}`

Update zone configuration.

**Request Body:**
```json
{
  "name": "Updated Zone Name",
  "polygon": [[150, 150], [350, 150], [350, 450], [150, 450]]
}
```

### Delete Zone

**DELETE** `/zones/{zone_id}`

Delete a zone.

**Response:** `204 No Content`

---

## Events

### List Events

**GET** `/events`

List events with optional filters.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| camera_id | string | Filter by camera |
| zone_id | string | Filter by zone |
| event_type | string | Filter by event type |
| status | string | Filter by status (NEW, ACKNOWLEDGED, RESOLVED, FALSE_POSITIVE) |
| severity | string | Filter by severity |
| start_time | datetime | Filter events after time |
| end_time | datetime | Filter events before time |
| limit | integer | Max results (default: 100) |
| offset | integer | Pagination offset |

**Response:**
```json
[
  {
    "event_id": "EVT-00125",
    "event_type": "INTRUSION",
    "camera_id": "CAM-001",
    "zone_id": "Z001",
    "object_type": "person",
    "tracking_id": "P023",
    "confidence": 0.94,
    "severity": "critical",
    "status": "NEW",
    "snapshot_path": "/evidence/snapshots/EVT-00125.jpg",
    "timestamp": "2024-08-25T10:30:00",
    "acknowledged_at": null,
    "resolved_at": null
  }
]
```

### Get Event Statistics

**GET** `/events/stats`

Get aggregated event statistics.

**Response:**
```json
{
  "total": 150,
  "new": 5,
  "acknowledged": 12,
  "resolved": 130,
  "false_positive": 3
}
```

### Get Event

**GET** `/events/{event_id}`

Get details for a specific event.

### Acknowledge Event

**POST** `/events/{event_id}/acknowledge`

Mark an event as acknowledged.

**Request Body:**
```json
{
  "acknowledged_by": "operator1",
  "notes": "Investigating the alert"
}
```

### Resolve Event

**POST** `/events/{event_id}/resolve`

Mark an event as resolved.

**Request Body:**
```json
{
  "resolved_by": "operator1",
  "notes": "False alarm - maintenance worker"
}
```

### Mark False Positive

**POST** `/events/{event_id}/false-positive`

Mark an event as a false positive.

**Request Body:**
```json
{
  "resolved_by": "operator1",
  "notes": "Shadows from passing vehicle"
}
```

---

## Health

### Basic Health Check

**GET** `/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "IBVAP API",
  "version": "1.0.0"
}
```

### Database Health

**GET** `/health/db`

Check database connectivity.

**Response:**
```json
{
  "status": "healthy",
  "database": "connected"
}
```

### Detailed Health

**GET** `/health/detailed`

Get detailed system health status.

**Response:**
```json
{
  "status": "healthy",
  "components": {
    "database": "connected",
    "detection_model": "available"
  }
}
```

---

## WebSocket

### Real-Time Alerts

**WS** `/ws/alerts`

WebSocket endpoint for real-time event notifications.

**Message Format:**
```json
{
  "type": "EVENT",
  "data": {
    "event_id": "EVT-00125",
    "event_type": "INTRUSION",
    "camera_id": "CAM-001",
    "zone_id": "Z001",
    "object_type": "person",
    "tracking_id": "P023",
    "confidence": 0.94,
    "severity": "critical",
    "timestamp": "2024-08-25T10:30:00"
  },
  "timestamp": "2024-08-25T10:30:00"
}
```

**Message Types:**
- `EVENT` - New intrusion event
- `DETECTION` - Detection results for frame
- `TRACKING` - Tracking updates
- `CAMERA_STATUS` - Camera status change

---

## Error Responses

All endpoints may return error responses:

```json
{
  "detail": "Error message description"
}
```

**Common Status Codes:**
- `400` - Bad Request
- `404` - Not Found
- `500` - Internal Server Error
