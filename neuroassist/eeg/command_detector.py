"""EEG intent detection -> NONE, NEXT_OBJECT, PREVIOUS_OBJECT, CONFIRM_SELECTION."""

import logging
from typing import Tuple

import numpy as np

from neuroassist.core.events import EEGCommand

logger = logging.getLogger(__name__)


class CommandDetector:
    """Detect blink/clench or threshold events for CONFIRM_SELECTION and navigation."""

    def __init__(
        self,
        blink_threshold: float = 0.5,
        clench_threshold: float = 0.5,
        cooldown_samples: int = 50,
    ):
        self._blink_threshold = blink_threshold
        self._clench_threshold = clench_threshold
        self._cooldown = cooldown_samples
        self._cooldown_counter = 0

    def process(self, channel_data: np.ndarray) -> Tuple[EEGCommand, float]:
        """
        Process EEG channels, return (command, confidence).
        Uses amplitude spikes as proxy for blink/clench in MVP.
        """
        if self._cooldown_counter > 0:
            self._cooldown_counter -= 1
            return EEGCommand.NONE, 0.0
        if channel_data.size == 0:
            return EEGCommand.NONE, 0.0
        # Simple spike detection: peak amplitude in any channel
        peak = np.max(np.abs(channel_data))
        if peak > self._clench_threshold:
            self._cooldown_counter = self._cooldown
            return EEGCommand.CONFIRM_SELECTION, min(1.0, peak)
        if peak > self._blink_threshold:
            self._cooldown_counter = self._cooldown
            # Blink could map to NEXT or CONFIRM; MVP uses CONFIRM
            return EEGCommand.CONFIRM_SELECTION, min(1.0, peak)
        return EEGCommand.NONE, 0.0


class KeyboardCommandSource:
    """Simulates EEG commands from keyboard for demo/testing without Muse."""

    def __init__(self):
        self._last_command = EEGCommand.NONE

    def set_command(self, cmd: EEGCommand) -> None:
        self._last_command = cmd

    def get_command(self) -> Tuple[EEGCommand, float]:
        cmd = self._last_command
        self._last_command = EEGCommand.NONE
        return cmd, 1.0 if cmd != EEGCommand.NONE else 0.0
