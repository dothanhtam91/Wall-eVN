"""Object detection -> [{label, bbox, center}]."""
from __future__ import annotations

import logging
from typing import Any

import cv2
import numpy as np

logger = logging.getLogger(__name__)

DEFAULT_OBJECT_STRUCT = {
    "label": str,
    "bbox": list,  # [x, y, w, h]
    "center": tuple,  # (cx, cy)
}


def _bbox_to_center(bbox: list[float]) -> tuple[float, float]:
    """Convert [x, y, w, h] to center (cx, cy)."""
    x, y, w, h = bbox
    cx = x + w / 2
    cy = y + h / 2
    return (cx, cy)


class ObjectDetector:
    """Detect tabletop objects using OpenCV contour/color or placeholder shapes."""

    def __init__(self, min_area: int = 500, max_area: int = 100000):
        self._min_area = min_area
        self._max_area = max_area

    def detect(self, frame: np.ndarray) -> list[dict[str, Any]]:
        """
        Detect objects in frame. Returns list of {label, bbox, center}.
        Uses color segmentation as MVP; can be replaced with YOLO later.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY_INV)
        contours, _ = cv2.findContours(
            thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        objects: list[dict[str, Any]] = []
        for i, cnt in enumerate(contours):
            area = cv2.contourArea(cnt)
            if area < self._min_area or area > self._max_area:
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            bbox = [float(x), float(y), float(w), float(h)]
            center = _bbox_to_center(bbox)
            objects.append(
                {
                    "label": f"object_{i}",
                    "bbox": bbox,
                    "center": center,
                }
            )
        return objects


class PlaceholderDetector:
    """Returns fixed demo objects when real detection is unavailable or for testing."""

    def __init__(self, frame_shape: tuple[int, ...] = (480, 640, 3)):
        self._shape = frame_shape

    def detect(self, frame: np.ndarray | None = None) -> list[dict[str, Any]]:
        """Return placeholder objects for demo."""
        h, w = (frame.shape[:2] if frame is not None else self._shape[:2])
        # Three demo objects spread across frame
        return [
            {"label": "cup", "bbox": [w * 0.2 - 30, h * 0.5 - 25, 60, 50], "center": (w * 0.2, h * 0.5)},
            {"label": "bottle", "bbox": [w * 0.5 - 25, h * 0.5 - 30, 50, 60], "center": (w * 0.5, h * 0.5)},
            {"label": "box", "bbox": [w * 0.8 - 40, h * 0.5 - 35, 80, 70], "center": (w * 0.8, h * 0.5)},
        ]
