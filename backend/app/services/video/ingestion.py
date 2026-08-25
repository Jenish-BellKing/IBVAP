"""
Video ingestion service for RTSP streams and video files.
"""
import cv2
import threading
import time
from typing import Optional, Callable
from datetime import datetime
import logging
from queue import Queue, Empty

logger = logging.getLogger(__name__)


class VideoIngestion:
    """
    Video ingestion class for RTSP streams and video files.
    Supports automatic reconnection and frame buffering.
    """

    def __init__(
        self,
        source: str,
        camera_id: str = "default",
        frame_callback: Optional[Callable] = None,
        reconnect_delay: int = 5,
        buffer_size: int = 30
    ):
        """
        Initialize video ingestion.

        Args:
            source: RTSP URL or video file path
            camera_id: Unique camera identifier
            frame_callback: Callback function for each frame
            reconnect_delay: Seconds to wait before reconnecting
            buffer_size: Maximum frames in buffer
        """
        self.source = source
        self.camera_id = camera_id
        self.frame_callback = frame_callback
        self.reconnect_delay = reconnect_delay
        self.buffer_size = buffer_size

        self.cap: Optional[cv2.VideoCapture] = None
        self.is_running = False
        self.is_connected = False
        self.last_frame_time: Optional[datetime] = None
        self.frame_count = 0
        self.error_count = 0

        self._thread: Optional[threading.Thread] = None
        self._frame_queue: Queue = Queue(maxsize=buffer_size)
        self._stop_event = threading.Event()

    def connect(self) -> bool:
        """Connect to video source."""
        try:
            # Release existing connection
            if self.cap is not None:
                self.cap.release()

            # Create new capture
            self.cap = cv2.VideoCapture(self.source)

            if not self.cap.isOpened():
                logger.error(f"Failed to open video source: {self.source}")
                self.is_connected = False
                return False

            # Set buffer size for RTSP streams
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

            self.is_connected = True
            logger.info(f"Connected to video source: {self.source}")
            return True

        except Exception as e:
            logger.error(f"Error connecting to video source: {e}")
            self.is_connected = False
            return False

    def disconnect(self):
        """Disconnect from video source."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.is_connected = False
        logger.info(f"Disconnected from video source: {self.source}")

    def start(self):
        """Start video ingestion thread."""
        if self.is_running:
            logger.warning("Video ingestion already running")
            return

        self._stop_event.clear()
        self.is_running = True
        self._thread = threading.Thread(target=self._ingestion_loop, daemon=True)
        self._thread.start()
        logger.info(f"Started video ingestion for camera: {self.camera_id}")

    def stop(self):
        """Stop video ingestion thread."""
        self._stop_event.set()
        self.is_running = False
        if self._thread is not None:
            self._thread.join(timeout=5)
        self.disconnect()
        logger.info(f"Stopped video ingestion for camera: {self.camera_id}")

    def _ingestion_loop(self):
        """Main ingestion loop running in separate thread."""
        while not self._stop_event.is_set():
            if not self.is_connected:
                if not self.connect():
                    logger.warning(f"Reconnection failed, waiting {self.reconnect_delay}s")
                    time.sleep(self.reconnect_delay)
                    continue

            ret, frame = self.cap.read()

            if not ret:
                logger.warning(f"Failed to read frame from {self.camera_id}")
                self.error_count += 1
                self.is_connected = False
                time.sleep(1)
                continue

            self.frame_count += 1
            self.last_frame_time = datetime.now()
            self.error_count = 0

            # Put frame in queue (non-blocking)
            try:
                self._frame_queue.put_nowait((frame, self.frame_count, datetime.now()))
            except:
                # Queue full, drop oldest frame
                try:
                    self._frame_queue.get_nowait()
                    self._frame_queue.put_nowait((frame, self.frame_count, datetime.now()))
                except:
                    pass

            # Call frame callback if provided
            if self.frame_callback:
                try:
                    self.frame_callback(frame, self.frame_count, self.camera_id)
                except Exception as e:
                    logger.error(f"Error in frame callback: {e}")

    def get_frame(self, timeout: float = 1.0) -> Optional[tuple]:
        """
        Get the latest frame from the queue.

        Args:
            timeout: Time to wait for a frame

        Returns:
            Tuple of (frame, frame_id, timestamp) or None
        """
        try:
            return self._frame_queue.get(timeout=timeout)
        except Empty:
            return None

    def get_status(self) -> dict:
        """Get current status of video ingestion."""
        return {
            "camera_id": self.camera_id,
            "source": self.source,
            "is_running": self.is_running,
            "is_connected": self.is_connected,
            "frame_count": self.frame_count,
            "last_frame_time": self.last_frame_time.isoformat() if self.last_frame_time else None,
            "error_count": self.error_count,
            "queue_size": self._frame_queue.qsize()
        }
