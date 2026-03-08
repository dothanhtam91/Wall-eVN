"""Robot arm abstract interface - hardware-agnostic control."""
from __future__ import annotations

from abc import ABC, abstractmethod


class RobotArm(ABC):
    """Abstract robot arm interface for xArm S1 or simulator."""

    @abstractmethod
    def connect(self) -> bool:
        """Connect to the robot. Returns True on success."""
        ...

    @abstractmethod
    def disconnect(self) -> None:
        """Disconnect from the robot."""
        ...

    @abstractmethod
    def home(self) -> bool:
        """Move to home position. Returns True on success."""
        ...

    @abstractmethod
    def move_xyz(self, x: float, y: float, z: float) -> bool:
        """Move end-effector to (x, y, z) in mm. Returns True on success."""
        ...

    @abstractmethod
    def open_gripper(self) -> bool:
        """Open the gripper. Returns True on success."""
        ...

    @abstractmethod
    def close_gripper(self) -> bool:
        """Close the gripper. Returns True on success."""
        ...

    @property
    @abstractmethod
    def is_connected(self) -> bool:
        """Return True if robot is connected."""
        ...


class MockRobotArm(RobotArm):
    """Simulator for development when xArm hardware is unavailable."""

    def __init__(self, config: dict | None = None):
        self._config = config or {}
        self._connected = False
        self._position = (0.0, 0.0, 0.0)

    def connect(self) -> bool:
        self._connected = True
        return True

    def disconnect(self) -> None:
        self._connected = False

    def home(self) -> bool:
        if not self._connected:
            return False
        self._position = (0.0, 0.0, 150.0)
        return True

    def move_xyz(self, x: float, y: float, z: float) -> bool:
        if not self._connected:
            return False
        self._position = (x, y, z)
        return True

    def open_gripper(self) -> bool:
        return self._connected

    def close_gripper(self) -> bool:
        return self._connected

    @property
    def is_connected(self) -> bool:
        return self._connected
