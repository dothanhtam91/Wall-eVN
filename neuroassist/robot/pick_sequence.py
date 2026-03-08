"""Fixed pick-and-place sequence."""

import logging
import time
from typing import Tuple

from neuroassist.robot.safety import SafetyController

logger = logging.getLogger(__name__)


class PickSequence:
    """Executes a fixed pick-and-place routine at a given target position."""

    def __init__(
        self,
        arm,
        safety: SafetyController,
        approach_height: float = 150.0,
        pick_height: float = 30.0,
        drop_position: Tuple[float, float, float] = (0.0, 0.0, 150.0),
    ):
        self._arm = arm
        self._safety = safety
        self._approach_height = approach_height
        self._pick_height = pick_height
        self._drop_position = drop_position

    def run(self, target_x: float, target_y: float) -> bool:
        """
        Run pick sequence: home -> above target -> lower -> close gripper ->
        lift -> drop -> release -> home.
        Returns True on success. Acquires motion lock.
        """
        if not self._safety.acquire_motion_lock():
            logger.warning("Pick sequence blocked: motion lock unavailable")
            return False
        try:
            if not self._arm.is_connected:
                logger.error("Robot not connected")
                return False
            if self._safety.is_emergency_stop():
                return False
            self._execute_sequence(target_x, target_y)
            return True
        except Exception as e:
            logger.exception("Pick sequence failed: %s", e)
            return False
        finally:
            self._safety.release_motion_lock()

    def _execute_sequence(self, target_x: float, target_y: float) -> None:
        """Internal sequence steps."""
        logger.info("Pick sequence starting at (%g, %g)", target_x, target_y)
        # 1. Home
        self._arm.home()
        time.sleep(0.5)
        # 2. Above target
        self._arm.move_xyz(target_x, target_y, self._approach_height)
        time.sleep(0.5)
        # 3. Open gripper
        self._arm.open_gripper()
        time.sleep(0.3)
        # 4. Lower to pick
        self._arm.move_xyz(target_x, target_y, self._pick_height)
        time.sleep(0.5)
        # 5. Close gripper
        self._arm.close_gripper()
        time.sleep(0.5)
        # 6. Lift
        self._arm.move_xyz(target_x, target_y, self._approach_height)
        time.sleep(0.5)
        # 7. Move to drop zone
        self._arm.move_xyz(*self._drop_position)
        time.sleep(0.5)
        # 8. Release
        self._arm.open_gripper()
        time.sleep(0.3)
        # 9. Home
        self._arm.home()
        logger.info("Pick sequence complete")
