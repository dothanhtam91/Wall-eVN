"""Bounding box and selection overlay drawing."""

from typing import Any

import cv2
import numpy as np

COLOR_BOX = (100, 115, 130)      # Muted gray
COLOR_SELECTED = (0, 245, 255)   # Neon cyan (BGR)
COLOR_LABEL = (230, 230, 230)
THICKNESS_BOX = 2
THICKNESS_SELECTED = 3


def draw_objects(
    frame: np.ndarray,
    objects: list[dict[str, Any]],
    selected_index: int = -1,
) -> np.ndarray:
    """
    Draw bounding boxes and labels on frame.
    Highlights the object at selected_index.
    """
    out = frame.copy()
    for i, obj in enumerate(objects):
        bbox = obj.get("bbox", [0, 0, 0, 0])
        label = obj.get("label", "")
        x, y, w, h = (int(v) for v in bbox)
        is_selected = i == selected_index
        color = COLOR_SELECTED if is_selected else COLOR_BOX
        thickness = THICKNESS_SELECTED if is_selected else THICKNESS_BOX
        cv2.rectangle(out, (x, y), (x + w, y + h), color, thickness)
        cv2.putText(
            out,
            label,
            (x, y - 6),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            COLOR_LABEL,
            1,
            cv2.LINE_AA,
        )
    return out
