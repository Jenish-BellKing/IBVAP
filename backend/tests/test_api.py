"""
Integration tests for API endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db


# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    """Create test client."""
    # Create tables
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    # Drop tables after tests
    Base.metadata.drop_all(bind=engine)


class TestHealthEndpoints:
    """Tests for health check endpoints."""

    def test_health_check(self, client):
        """Test basic health check."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "IBVAP API"

    def test_health_db_check(self, client):
        """Test database health check."""
        response = client.get("/api/v1/health/db")
        assert response.status_code == 200


class TestCameraEndpoints:
    """Tests for camera API endpoints."""

    def test_create_camera(self, client):
        """Test camera creation."""
        response = client.post(
            "/api/v1/cameras",
            json={
                "name": "Test Camera",
                "location": "Test Location",
                "stream_url": "rtsp://test:1234/stream"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Camera"
        assert data["location"] == "Test Location"
        assert data["status"] == "offline"

    def test_get_cameras(self, client):
        """Test listing cameras."""
        # Create a camera first
        client.post(
            "/api/v1/cameras",
            json={"name": "Camera 1", "stream_url": "rtsp://test1"}
        )
        client.post(
            "/api/v1/cameras",
            json={"name": "Camera 2", "stream_url": "rtsp://test2"}
        )

        response = client.get("/api/v1/cameras")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_camera(self, client):
        """Test getting a specific camera."""
        create_response = client.post(
            "/api/v1/cameras",
            json={"name": "Test Camera", "stream_url": "rtsp://test"}
        )
        camera_id = create_response.json()["id"]

        response = client.get(f"/api/v1/cameras/{camera_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == camera_id

    def test_update_camera(self, client):
        """Test updating a camera."""
        create_response = client.post(
            "/api/v1/cameras",
            json={"name": "Original Name", "stream_url": "rtsp://test"}
        )
        camera_id = create_response.json()["id"]

        response = client.put(
            f"/api/v1/cameras/{camera_id}",
            json={"name": "Updated Name"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"

    def test_delete_camera(self, client):
        """Test deleting a camera."""
        create_response = client.post(
            "/api/v1/cameras",
            json={"name": "To Delete", "stream_url": "rtsp://test"}
        )
        camera_id = create_response.json()["id"]

        response = client.delete(f"/api/v1/cameras/{camera_id}")
        assert response.status_code == 204

        # Verify deletion
        get_response = client.get(f"/api/v1/cameras/{camera_id}")
        assert get_response.status_code == 404


class TestZoneEndpoints:
    """Tests for zone API endpoints."""

    def test_create_zone(self, client):
        """Test zone creation."""
        response = client.post(
            "/api/v1/zones",
            json={
                "name": "Test Zone",
                "camera_id": "CAM-001",
                "zone_type": "restricted",
                "polygon": [[0, 0], [100, 0], [100, 100], [0, 100]]
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Zone"
        assert data["zone_type"] == "restricted"

    def test_get_zones(self, client):
        """Test listing zones."""
        client.post(
            "/api/v1/zones",
            json={
                "name": "Zone 1",
                "camera_id": "CAM-001",
                "zone_type": "restricted",
                "polygon": [[0, 0], [100, 0], [100, 100], [0, 100]]
            }
        )

        response = client.get("/api/v1/zones")
        assert response.status_code == 200
        assert len(response.json()) >= 1

    def test_get_zones_by_camera(self, client):
        """Test filtering zones by camera."""
        client.post(
            "/api/v1/zones",
            json={
                "name": "Zone for CAM-001",
                "camera_id": "CAM-001",
                "zone_type": "restricted",
                "polygon": [[0, 0], [100, 0], [100, 100], [0, 100]]
            }
        )
        client.post(
            "/api/v1/zones",
            json={
                "name": "Zone for CAM-002",
                "camera_id": "CAM-002",
                "zone_type": "restricted",
                "polygon": [[0, 0], [100, 0], [100, 100], [0, 100]]
            }
        )

        response = client.get("/api/v1/zones?camera_id=CAM-001")
        assert response.status_code == 200
        data = response.json()
        assert all(z["camera_id"] == "CAM-001" for z in data)


class TestEventEndpoints:
    """Tests for event API endpoints."""

    def test_get_events_empty(self, client):
        """Test getting events when none exist."""
        response = client.get("/api/v1/events")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_event_stats(self, client):
        """Test event statistics."""
        response = client.get("/api/v1/events/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "new" in data
        assert "acknowledged" in data

    def test_event_not_found(self, client):
        """Test getting non-existent event."""
        response = client.get("/api/v1/events/EVT-99999")
        assert response.status_code == 404
