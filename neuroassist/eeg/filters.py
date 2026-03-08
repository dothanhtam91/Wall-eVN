"""Band-pass and artifact reduction filters."""

from typing import List

import numpy as np
from scipy import signal


def bandpass(
    data: np.ndarray,
    low_hz: float,
    high_hz: float,
    sample_rate: float,
    order: int = 4,
) -> np.ndarray:
    """Apply band-pass filter."""
    nyq = sample_rate / 2
    low = max(low_hz / nyq, 0.001)
    high = min(high_hz / nyq, 0.999)
    b, a = signal.butter(order, [low, high], btype="band")
    return signal.filtfilt(b, a, data, axis=-1)


def notch(data: np.ndarray, freq_hz: float, sample_rate: float, q: float = 30.0) -> np.ndarray:
    """Apply notch filter to remove power-line artifact."""
    nyq = sample_rate / 2
    w0 = freq_hz / nyq
    b, a = signal.iirnotch(w0, q)
    return signal.filtfilt(b, a, data, axis=-1)


def moving_average(data: np.ndarray, window: int = 5) -> np.ndarray:
    """Smooth with moving average."""
    return np.convolve(data, np.ones(window) / window, mode="same")
