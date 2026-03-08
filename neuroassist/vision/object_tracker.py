"""Object tracking across frames - stub for future extension."""
from __future__ import annotations

import logging
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)


class ObjectTracker:
    """Stub tracker; returns objects as-is. Can be extended for temporal tracking."""

    def update(self, frame: np.ndarray, objects: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Pass-through for MVP. Future: track object IDs across frames."""
        return objects
