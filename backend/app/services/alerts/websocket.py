"""
Real-time alert service using WebSocket.
"""
import json
import asyncio
from typing import Set, Dict, Optional
from datetime import datetime
import logging
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections for real-time alerts.
    """

    def __init__(self):
        """Initialize connection manager."""
        self.active_connections: Set[WebSocket] = set()
        self.connection_metadata: Dict[WebSocket, dict] = {}

    async def connect(self, websocket: WebSocket):
        """
        Accept a new WebSocket connection.

        Args:
            websocket: WebSocket connection
        """
        await websocket.accept()
        self.active_connections.add(websocket)
        self.connection_metadata[websocket] = {
            "connected_at": datetime.now(),
            "client_host": websocket.client.host if websocket.client else "unknown"
        }
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """
        Remove a WebSocket connection.

        Args:
            websocket: WebSocket connection
        """
        self.active_connections.discard(websocket)
        if websocket in self.connection_metadata:
            del self.connection_metadata[websocket]
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """
        Send a message to a specific client.

        Args:
            message: Message dictionary
            websocket: Target WebSocket
        """
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            self.disconnect(websocket)

    async def broadcast(self, message: dict):
        """
        Broadcast a message to all connected clients.

        Args:
            message: Message dictionary
        """
        if not self.active_connections:
            return

        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.add(connection)

        # Clean up disconnected clients
        for connection in disconnected:
            self.disconnect(connection)

    async def broadcast_event(self, event: dict):
        """
        Broadcast an event alert to all clients.

        Args:
            event: Event dictionary
        """
        message = {
            "type": "EVENT",
            "data": event,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(message)
        logger.info(f"Broadcasted event: {event.get('event_id')}")

    async def broadcast_detection(self, camera_id: str, detections: list, frame_id: int):
        """
        Broadcast detection results.

        Args:
            camera_id: Camera ID
            detections: List of detections
            frame_id: Frame number
        """
        message = {
            "type": "DETECTION",
            "camera_id": camera_id,
            "detections": detections,
            "frame_id": frame_id,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(message)

    async def broadcast_tracking(self, camera_id: str, tracks: list, frame_id: int):
        """
        Broadcast tracking results.

        Args:
            camera_id: Camera ID
            tracks: List of tracks
            frame_id: Frame number
        """
        message = {
            "type": "TRACKING",
            "camera_id": camera_id,
            "tracks": tracks,
            "frame_id": frame_id,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(message)

    async def broadcast_camera_status(self, camera_id: str, status: dict):
        """
        Broadcast camera status update.

        Args:
            camera_id: Camera ID
            status: Camera status dictionary
        """
        message = {
            "type": "CAMERA_STATUS",
            "camera_id": camera_id,
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(message)

    def get_connection_count(self) -> int:
        """Get number of active connections."""
        return len(self.active_connections)


# Global connection manager instance
manager = ConnectionManager()
