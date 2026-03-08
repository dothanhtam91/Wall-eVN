"""Motion controller with speed limits and workspace checks."""

import logging
from typing import TYPE_CHECKING

from neuroassist.robot.safety import SafetyController

if TYPE_CHECKING:
    from neuroassist.robot.arm_interface import RobotArm

logger = logging.getLogger(__name__)


class MotionController:
    """Wraps robot arm with safety checks before each motion."""

    def __init__(self, arm: "RobotArm", safety: SafetyController):
        self._arm = arm
        self._safety = safety

    def move_xyz(self, x: float, y: float, z: float) -> bool:
        """Move to (x, y, z) if within workspace. Returns True on success."""
        if not self._arm.is_connected:
            logger.error("Robot not connected")
            return False
        if self._safety.is_emergency_stop():
            logger.warning("Motion blocked: emergency stop")
            return False
        if not self._safety.in_workspace(x, y, z):
            logger.warning(f"Position ({x}, {y}, {z}) outside workspace")
            return False
        return self._arm.move_xyz(x, y, z)
