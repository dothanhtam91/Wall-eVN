"""Safety: workspace limits, motion lock, emergency stop, idle timeout."""

import time
import logging
from threading import Lock

logger = logging.getLogger(__name__)


class SafetyController:
    """Enforces workspace limits, motion lock, emergency stop, and idle timeout."""

    def __init__(
        self,
        workspace_x_min: float,
        workspace_x_max: float,
        workspace_y_min: float,
        workspace_y_max: float,
        workspace_z_min: float,
        workspace_z_max: float,
        max_speed: float,
        idle_timeout_seconds: float = 60.0,
    ):
        self._x_min = workspace_x_min
        self._x_max = workspace_x_max
        self._y_min = workspace_y_min
        self._y_max = workspace_y_max
        self._z_min = workspace_z_min
        self._z_max = workspace_z_max
        self._max_speed = max_speed
        self._idle_timeout = idle_timeout_seconds
        self._motion_lock = Lock()
        self._executing = False
        self._emergency_stop = False
        self._last_activity = time.monotonic()

    def in_workspace(self, x: float, y: float, z: float) -> bool:
        """Check if (x, y, z) is within workspace bounds."""
        return (
            self._x_min <= x <= self._x_max
            and self._y_min <= y <= self._y_max
            and self._z_min <= z <= self._z_max
        )

    def acquire_motion_lock(self) -> bool:
        """Acquire motion lock for execution. Returns False if lock held or emergency stop."""
        if self._emergency_stop:
            logger.warning("Cannot acquire motion lock: emergency stop active")
            return False
        if self._motion_lock.locked():
            return False
        self._motion_lock.acquire()
        self._executing = True
        self._touch_activity()
        return True

    def release_motion_lock(self) -> None:
        """Release motion lock after execution completes."""
        self._executing = False
        try:
            self._motion_lock.release()
        except RuntimeError:
            pass  # Lock not held
        self._touch_activity()

    def is_executing(self) -> bool:
        """Return True if a motion sequence is in progress."""
        return self._executing

    def emergency_stop(self) -> None:
        """Trigger emergency stop. Blocks new commands until reset."""
        self._emergency_stop = True
        logger.critical("Emergency stop triggered")

    def reset_emergency_stop(self) -> None:
        """Reset emergency stop. Requires explicit call after manual verification."""
        self._emergency_stop = False
        logger.info("Emergency stop reset")

    def is_emergency_stop(self) -> bool:
        """Return True if emergency stop is active."""
        return self._emergency_stop

    def check_idle_timeout(self) -> bool:
        """Return True if idle timeout exceeded."""
        return (time.monotonic() - self._last_activity) > self._idle_timeout

    def _touch_activity(self) -> None:
        """Update last activity timestamp."""
        self._last_activity = time.monotonic()
