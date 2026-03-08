"""State machine - orchestrates EEG, vision, robot, and UI."""
from __future__ import annotations

import logging
from typing import Any, Callable

from neuroassist.core.events import EEGCommand, SystemState

logger = logging.getLogger(__name__)


class StateMachine:
    """Orchestrates interaction flow: DETECTING_OBJECTS -> TARGET_SELECTED -> WAITING_CONFIRMATION -> EXECUTING_PICK -> SUCCESS."""

    def __init__(
        self,
        on_state_change: Callable[[SystemState], None] | None = None,
    ):
        self._state = SystemState.INIT
        self._selected_index = -1
        self._objects: list[dict[str, Any]] = []
        self._on_state_change = on_state_change

    @property
    def state(self) -> SystemState:
        return self._state

    @property
    def selected_index(self) -> int:
        return self._selected_index

    @property
    def objects(self) -> list[dict[str, Any]]:
        return self._objects

    def set_objects(self, objects: list[dict[str, Any]]) -> None:
        """Update detected objects and selection index."""
        self._objects = objects
        if self._state == SystemState.DETECTING_OBJECTS or self._state == SystemState.TARGET_SELECTED:
            if objects:
                if self._selected_index < 0 or self._selected_index >= len(objects):
                    self._selected_index = 0
                self._set_state(SystemState.TARGET_SELECTED)
            else:
                self._selected_index = -1
                self._set_state(SystemState.DETECTING_OBJECTS)

    def apply_eeg_command(self, command: EEGCommand) -> None:
        """React to EEG intent."""
        if self._state == SystemState.EXECUTING_PICK:
            return  # Lock input during robot execution
        if command == EEGCommand.CONFIRM_SELECTION:
            if self._state in (SystemState.TARGET_SELECTED, SystemState.WAITING_CONFIRMATION):
                self._set_state(SystemState.EXECUTING_PICK)
        elif command == EEGCommand.NEXT_OBJECT and self._objects:
            self._selected_index = (self._selected_index + 1) % len(self._objects)
            if self._state == SystemState.TARGET_SELECTED or self._state == SystemState.WAITING_CONFIRMATION:
                self._set_state(SystemState.TARGET_SELECTED)
        elif command == EEGCommand.PREVIOUS_OBJECT and self._objects:
            self._selected_index = (self._selected_index - 1) % len(self._objects)
            if self._state == SystemState.TARGET_SELECTED or self._state == SystemState.WAITING_CONFIRMATION:
                self._set_state(SystemState.TARGET_SELECTED)

    def enter_detecting(self) -> None:
        """Transition to DETECTING_OBJECTS."""
        self._set_state(SystemState.DETECTING_OBJECTS)

    def enter_ready(self) -> None:
        """Transition to READY."""
        self._set_state(SystemState.READY)

    def enter_waiting_confirmation(self) -> None:
        """Transition to WAITING_CONFIRMATION."""
        self._set_state(SystemState.WAITING_CONFIRMATION)

    def pick_complete(self, success: bool) -> None:
        """Called after pick sequence finishes."""
        self._set_state(SystemState.SUCCESS if success else SystemState.ERROR)

    def reset_after_success(self) -> None:
        """Reset to DETECTING_OBJECTS after success."""
        self._set_state(SystemState.DETECTING_OBJECTS)

    def reset_after_error(self) -> None:
        """Reset to DETECTING_OBJECTS after error."""
        self._set_state(SystemState.DETECTING_OBJECTS)

    def get_selected_object(self) -> dict[str, Any] | None:
        """Return the currently selected object or None."""
        if 0 <= self._selected_index < len(self._objects):
            return self._objects[self._selected_index]
        return None

    def _set_state(self, state: SystemState) -> None:
        self._state = state
        if self._on_state_change:
            self._on_state_change(state)
