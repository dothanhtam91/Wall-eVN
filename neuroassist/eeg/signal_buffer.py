"""Rolling signal buffer for feature extraction."""

from collections import deque

import numpy as np


class SignalBuffer:
    """Circular buffer of EEG samples for sliding-window analysis."""

    def __init__(self, sample_rate: float, buffer_seconds: float, n_channels: int = 4):
        self._sample_rate = sample_rate
        self._n_channels = n_channels
        n_samples = int(sample_rate * buffer_seconds)
        self._buffer = np.zeros((n_channels, n_samples))
        self._head = 0
        self._size = 0

    def push(self, samples: np.ndarray) -> None:
        """Append samples (channels x samples)."""
        n = samples.shape[1]
        cap = self._buffer.shape[1]
        for i in range(n):
            self._buffer[:, self._head % cap] = samples[:, i]
            self._head = (self._head + 1) % cap
            self._size = min(self._size + 1, cap)

    def get_data(self) -> np.ndarray:
        """Return full buffer content (channels x samples), oldest first."""
        if self._size == 0:
            return np.zeros((self._n_channels, 0))
        cap = self._buffer.shape[1]
        idx = (self._head - self._size) % cap
        if idx + self._size <= cap:
            return self._buffer[:, idx : idx + self._size].copy()
        part1 = self._buffer[:, idx:].copy()
        part2 = self._buffer[:, : self._head].copy()
        return np.concatenate([part1, part2], axis=1)

    @property
    def size(self) -> int:
        return self._size
