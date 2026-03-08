"""Event definitions for state machine and module communication."""

from enum import Enum


class EEGCommand(Enum):
    """EEG-derived intent commands."""

    NONE = "none"
    NEXT_OBJECT = "next_object"
    PREVIOUS_OBJECT = "previous_object"
    CONFIRM_SELECTION = "confirm_selection"


class SystemState(Enum):
    """State machine states."""

    INIT = "init"
    READY = "ready"
    DETECTING_OBJECTS = "detecting_objects"
    TARGET_SELECTED = "target_selected"
    WAITING_CONFIRMATION = "waiting_confirmation"
    EXECUTING_PICK = "executing_pick"
    SUCCESS = "success"
    ERROR = "error"
