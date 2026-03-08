"""2D image-to-robot coordinate transform."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# Zone-based fallback: left, center, right -> predefined robot (x, y)
DEFAULT_ZONES = {
    "left": (-200.0, 0.0),
    "center": (0.0, 0.0),
    "right": (200.0, 0.0),
}


class TableMap:
    """Maps pixel coordinates to robot table coordinates."""

    def __init__(
        self,
        calibration_path: Path | None = None,
        frame_width: int = 640,
        frame_height: int = 480,
    ):
        self._M: np.ndarray | None = None
        self._zones = DEFAULT_ZONES.copy()
        self._frame_width = frame_width
        self._frame_height = frame_height
        if calibration_path and calibration_path.exists():
            self._load_calibration(calibration_path)

    def _load_calibration(self, path: Path) -> None:
        """Load four-point calibration and compute 2D homography."""
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        points = data.get("points", [])
        if len(points) < 4:
            logger.warning("Calibration needs 4 points; using zones")
            return
        src = np.array([[p["pixel"][0], p["pixel"][1]] for p in points[:4]], dtype=np.float32)
        dst = np.array([[p["robot"][0], p["robot"][1]] for p in points[:4]], dtype=np.float32)
        self._M, _ = cv2.findHomography(src, dst)
        if self._M is None:
            logger.warning("Homography failed; using zones")
            self._M = None

    def pixel_to_robot(self, px: float, py: float) -> Tuple[float, float]:
        """Convert pixel (px, py) to robot (x, y) in mm."""
        if self._M is not None:
            p = np.array([[px, py, 1]], dtype=np.float32)
            r = self._M @ p.T
            rx = r[0, 0] / r[2, 0]
            ry = r[1, 0] / r[2, 0]
            return (rx, ry)
        # Zone fallback: map pixel x fraction to left/center/right
        frac_x = px / max(1, self._frame_width)
        if frac_x < 0.33:
            zone = "left"
        elif frac_x < 0.66:
            zone = "center"
        else:
            zone = "right"
        return self._zones.get(zone, self._zones["center"])

    def set_zone(self, zone_name: str, robot_x: float, robot_y: float) -> None:
        """Update zone position for fallback mapping."""
        self._zones[zone_name] = (robot_x, robot_y)


