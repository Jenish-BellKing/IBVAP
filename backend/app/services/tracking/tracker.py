"""
Multi-object tracking using ByteTrack algorithm.
"""
import numpy as np
from typing import List, Dict, Optional
from datetime import datetime
from scipy.optimize import linear_sum_assignment
import logging

logger = logging.getLogger(__name__)


class KalmanFilter:
    """Simple Kalman filter for tracking."""

    def __init__(self, bbox: np.ndarray):
        """Initialize Kalman filter with initial bounding box."""
        self.dim_x = 8  # State: [x, y, w, h, vx, vy, vw, vh]
        self.dim_z = 4  # Measurement: [x, y, w, h]

        # State transition matrix
        self.F = np.eye(self.dim_x)
        self.F[:4, 4:] = np.eye(4)

        # Measurement matrix
        self.H = np.zeros((self.dim_z, self.dim_x))
        self.H[:4, :4] = np.eye(4)

        # Covariance matrices
        self.P = np.eye(self.dim_x) * 10
        self.Q = np.eye(self.dim_x) * 0.01
        self.R = np.eye(self.dim_z) * 1

        # Initialize state
        self.x = np.zeros(self.dim_x)
        self.x[:4] = bbox

    def predict(self):
        """Predict next state."""
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q
        return self.x[:4]

    def update(self, bbox: np.ndarray):
        """Update state with measurement."""
        z = bbox
        y = z - self.H @ self.x
        S = self.H @ self.P @ self.H.T + self.R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        self.x = self.x + K @ y
        self.P = (np.eye(self.dim_x) - K @ self.H) @ self.P
        return self.x[:4]

    def get_state(self) -> np.ndarray:
        """Get current state."""
        return self.x[:4].copy()


class Track:
    """Single object track."""

    _id_counter = 0

    def __init__(self, detection: dict, max_age: int = 30, min_hits: int = 3):
        """
        Initialize a track.

        Args:
            detection: Initial detection
            max_age: Maximum frames to keep track alive without updates
            min_hits: Minimum hits before track is confirmed
        """
        Track._id_counter += 1
        self.track_id = f"P{Track._id_counter:04d}" if detection["class_name"] == "person" else f"V{Track._id_counter:04d}"
        self.class_name = detection["class_name"]
        self.class_id = detection["class_id"]

        bbox = np.array([
            detection["bbox"]["x1"],
            detection["bbox"]["y1"],
            detection["bbox"]["x2"] - detection["bbox"]["x1"],
            detection["bbox"]["y2"] - detection["bbox"]["y1"]
        ])

        self.kalman = KalmanFilter(bbox)
        self.confidence = detection["confidence"]
        self.max_age = max_age
        self.min_hits = min_hits

        self.age = 0
        self.hits = 1
        self.time_since_update = 0
        self.trajectory: List[List[float]] = []

        # Store trajectory point
        center_x = (detection["bbox"]["x1"] + detection["bbox"]["x2"]) / 2
        center_y = (detection["bbox"]["y1"] + detection["bbox"]["y2"]) / 2
        self.trajectory.append([center_x, center_y])

        self.created_at = datetime.now()
        self.last_updated = datetime.now()

    def predict(self):
        """Predict next state."""
        self.age += 1
        self.time_since_update += 1
        predicted_bbox = self.kalman.predict()
        return predicted_bbox

    def update(self, detection: dict):
        """Update track with new detection."""
        bbox = np.array([
            detection["bbox"]["x1"],
            detection["bbox"]["y1"],
            detection["bbox"]["x2"] - detection["bbox"]["x1"],
            detection["bbox"]["y2"] - detection["bbox"]["y1"]
        ])

        self.kalman.update(bbox)
        self.confidence = detection["confidence"]
        self.hits += 1
        self.time_since_update = 0
        self.last_updated = datetime.now()

        # Update trajectory
        center_x = (detection["bbox"]["x1"] + detection["bbox"]["x2"]) / 2
        center_y = (detection["bbox"]["y1"] + detection["bbox"]["y2"]) / 2
        self.trajectory.append([center_x, center_y])

        # Limit trajectory length
        if len(self.trajectory) > 100:
            self.trajectory = self.trajectory[-100:]

    def get_bbox(self) -> dict:
        """Get current bounding box."""
        state = self.kalman.get_state()
        x, y, w, h = state
        return {
            "x1": float(x),
            "y1": float(y),
            "x2": float(x + w),
            "y2": float(y + h)
        }

    def is_confirmed(self) -> bool:
        """Check if track is confirmed."""
        return self.hits >= self.min_hits

    def is_dead(self) -> bool:
        """Check if track should be removed."""
        return self.time_since_update > self.max_age

    def to_dict(self) -> dict:
        """Convert track to dictionary."""
        bbox = self.get_bbox()
        return {
            "track_id": self.track_id,
            "class_name": self.class_name,
            "confidence": self.confidence,
            "bbox": bbox,
            "trajectory": self.trajectory[-10:],  # Last 10 points
            "age": self.age,
            "hits": self.hits,
            "is_confirmed": self.is_confirmed(),
            "timestamp": self.last_updated.isoformat()
        }


class ByteTracker:
    """
    ByteTrack multi-object tracker.
    Implements the ByteTrack tracking algorithm for robust multi-object tracking.
    """

    def __init__(
        self,
        max_age: int = 30,
        min_hits: int = 3,
        iou_threshold: float = 0.3,
        track_thresh: float = 0.5,
        match_thresh: float = 0.8
    ):
        """
        Initialize ByteTracker.

        Args:
            max_age: Maximum frames to keep track alive
            min_hits: Minimum hits before track is confirmed
            iou_threshold: IoU threshold for associating detections with tracks
            track_thresh: Confidence threshold for high-confidence detections
            match_thresh: Threshold for matching tracks
        """
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.track_thresh = track_thresh
        self.match_thresh = match_thresh

        self.tracks: List[Track] = []
        self.frame_count = 0

        logger.info(f"ByteTracker initialized: max_age={max_age}, min_hits={min_hits}")

    def update(self, detections: List[dict], camera_id: str = "default") -> List[dict]:
        """
        Update tracker with new detections.

        Args:
            detections: List of detections
            camera_id: Camera identifier

        Returns:
            List of active tracks
        """
        self.frame_count += 1

        # Predict new locations of existing tracks
        for track in self.tracks:
            track.predict()

        # Separate high and low confidence detections
        high_det = [d for d in detections if d["confidence"] >= self.track_thresh]
        low_det = [d for d in detections if d["confidence"] < self.track_thresh]

        # Get confirmed and unconfirmed tracks
        confirmed_tracks = [t for t in self.tracks if t.is_confirmed()]
        unconfirmed_tracks = [t for t in self.tracks if not t.is_confirmed()]

        # First association: high confidence detections with confirmed tracks
        matches1, unmatched_dets1, unmatched_tracks1 = self._associate(
            high_det, confirmed_tracks, self.iou_threshold
        )

        # Update matched tracks
        for track_idx, det_idx in matches1:
            self.tracks[track_idx].update(high_det[det_idx])

        # Second association: low confidence detections with remaining tracks
        remaining_tracks = [self.tracks[i] for i in unmatched_tracks1]
        remaining_tracks.extend(unconfirmed_tracks)

        matches2, unmatched_dets2, unmatched_tracks2 = self._associate(
            low_det, remaining_tracks, self.iou_threshold
        )

        # Update matched tracks
        for track_idx, det_idx in matches2:
            remaining_tracks[track_idx].update(low_det[det_idx])

        # Create new tracks for unmatched detections
        all_matched_dets = set([det_idx for _, det_idx in matches1])
        all_matched_dets.update([det_idx for _, det_idx in matches2])

        for det_idx, det in enumerate(high_det):
            if det_idx not in all_matched_dets:
                new_track = Track(det, self.max_age, self.min_hits)
                self.tracks.append(new_track)

        # Remove dead tracks
        self.tracks = [t for t in self.tracks if not t.is_dead()]

        # Return confirmed tracks
        active_tracks = [t.to_dict() for t in self.tracks if t.is_confirmed()]

        # Add camera_id to each track
        for track in active_tracks:
            track["camera_id"] = camera_id

        return active_tracks

    def _associate(
        self,
        detections: List[dict],
        tracks: List[Track],
        threshold: float
    ) -> tuple:
        """
        Associate detections with tracks using IoU.

        Args:
            detections: List of detections
            tracks: List of tracks
            threshold: IoU threshold

        Returns:
            Tuple of (matches, unmatched_detections, unmatched_tracks)
        """
        if len(detections) == 0:
            return [], [], list(range(len(tracks)))

        if len(tracks) == 0:
            return [], list(range(len(detections))), []

        # Compute IoU matrix
        iou_matrix = np.zeros((len(detections), len(tracks)))

        for d_idx, det in enumerate(detections):
            for t_idx, track in enumerate(tracks):
                iou = self._compute_iou(det["bbox"], track.get_bbox())
                iou_matrix[d_idx, t_idx] = iou

        # Use Hungarian algorithm for assignment
        cost_matrix = 1 - iou_matrix
        det_indices, track_indices = linear_sum_assignment(cost_matrix)

        matches = []
        unmatched_dets = list(range(len(detections)))
        unmatched_tracks = list(range(len(tracks)))

        for d_idx, t_idx in zip(det_indices, track_indices):
            if iou_matrix[d_idx, t_idx] >= threshold:
                matches.append((t_idx, d_idx))
                unmatched_dets.remove(d_idx)
                unmatched_tracks.remove(t_idx)

        return matches, unmatched_dets, unmatched_tracks

    def _compute_iou(self, bbox1: dict, bbox2: dict) -> float:
        """Compute IoU between two bounding boxes."""
        x1 = max(bbox1["x1"], bbox2["x1"])
        y1 = max(bbox1["y1"], bbox2["y1"])
        x2 = min(bbox1["x2"], bbox2["x2"])
        y2 = min(bbox1["y2"], bbox2["y2"])

        intersection = max(0, x2 - x1) * max(0, y2 - y1)

        area1 = (bbox1["x2"] - bbox1["x1"]) * (bbox1["y2"] - bbox1["y1"])
        area2 = (bbox2["x2"] - bbox2["x1"]) * (bbox2["y2"] - bbox2["y1"])

        union = area1 + area2 - intersection

        if union == 0:
            return 0

        return intersection / union

    def reset(self):
        """Reset tracker state."""
        self.tracks = []
        self.frame_count = 0
        Track._id_counter = 0
        logger.info("Tracker reset")
