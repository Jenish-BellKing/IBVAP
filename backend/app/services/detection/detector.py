"""
Object detection service using YOLO models.
"""
import cv2
import numpy as np
from typing import List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Import YOLO (lazy import to handle missing dependency gracefully)
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    logger.warning("Ultralytics not installed. Detection will be unavailable.")


class Detector:
    """
    Object detection using YOLO models.
    Detects persons and vehicles from video frames.
    """

    # Target classes for border surveillance
    TARGET_CLASSES = {
        0: "person",
        1: "bicycle",
        2: "car",
        3: "motorcycle",
        5: "bus",
        7: "truck"
    }

    def __init__(
        self,
        model_name: str = "yolov8n.pt",
        confidence_threshold: float = 0.5,
        device: str = "cpu",
        target_classes: Optional[List[int]] = None
    ):
        """
        Initialize the detector.

        Args:
            model_name: YOLO model variant (yolov8n, yolov8s, yolov8m, yolov8l, yolov8x)
            confidence_threshold: Minimum confidence for detections
            device: Device for inference ('cpu' or 'cuda')
            target_classes: List of class IDs to detect (None for all target classes)
        """
        if not YOLO_AVAILABLE:
            raise RuntimeError("Ultralytics package not installed. Install with: pip install ultralytics")

        self.model_name = model_name
        self.confidence_threshold = confidence_threshold
        self.device = device
        self.target_classes = target_classes or list(self.TARGET_CLASSES.keys())

        # Load model
        logger.info(f"Loading YOLO model: {model_name} on {device}")
        self.model = YOLO(model_name)
        self.model.to(device)

        logger.info(f"Detector initialized with confidence threshold: {confidence_threshold}")

    def detect(self, frame: np.ndarray, camera_id: str = "default") -> List[dict]:
        """
        Detect objects in a frame.

        Args:
            frame: Input image frame (BGR format)
            camera_id: Camera identifier

        Returns:
            List of detection dictionaries
        """
        # Run inference
        results = self.model(frame, verbose=False, conf=self.confidence_threshold)

        detections = []

        for result in results:
            boxes = result.boxes

            for i in range(len(boxes)):
                # Get class and confidence
                class_id = int(boxes.cls[i])
                confidence = float(boxes.conf[i])

                # Filter by target classes
                if class_id not in self.target_classes:
                    continue

                # Get bounding box
                xyxy = boxes.xyxy[i].cpu().numpy()
                x1, y1, x2, y2 = xyxy

                class_name = self.TARGET_CLASSES.get(class_id, f"class_{class_id}")

                detection = {
                    "class_name": class_name,
                    "class_id": class_id,
                    "confidence": confidence,
                    "bbox": {
                        "x1": float(x1),
                        "y1": float(y1),
                        "x2": float(x2),
                        "y2": float(y2)
                    },
                    "timestamp": datetime.now().isoformat(),
                    "camera_id": camera_id
                }

                detections.append(detection)

        return detections

    def detect_with_annotations(self, frame: np.ndarray, camera_id: str = "default") -> tuple:
        """
        Detect objects and return annotated frame.

        Args:
            frame: Input image frame
            camera_id: Camera identifier

        Returns:
            Tuple of (detections, annotated_frame)
        """
        detections = self.detect(frame, camera_id)

        # Create annotated frame
        annotated_frame = frame.copy()

        for det in detections:
            bbox = det["bbox"]
            x1, y1, x2, y2 = int(bbox["x1"]), int(bbox["y1"]), int(bbox["x2"]), int(bbox["y2"])

            # Draw bounding box
            color = (0, 255, 0) if det["class_name"] == "person" else (255, 165, 0)
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)

            # Draw label
            label = f"{det['class_name']} {det['confidence']:.2f}"
            cv2.putText(
                annotated_frame,
                label,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                2
            )

        return detections, annotated_frame

    def get_model_info(self) -> dict:
        """Get model information."""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "confidence_threshold": self.confidence_threshold,
            "target_classes": [self.TARGET_CLASSES.get(c, f"class_{c}") for c in self.target_classes]
        }
