"""Extract features from raw EEG for ML clench detection (match Eeg_data.csv format)."""

from __future__ import annotations

import numpy as np
from scipy import signal as scipy_signal

# Band limits (Hz) - Muse 256 Hz
BANDS = {
    "delta": (1, 4),
    "theta": (4, 8),
    "alpha": (8, 13),
    "beta": (13, 30),
    "gamma": (30, 50),
}
LOG_EPS = 1e-8  # Avoid log(0)
CH4_FILL = -18.420680743952367  # log(1e-8), matches training data when ch4 empty


def _bandpower(signal: np.ndarray, low: float, high: float, sr: float) -> float:
    """Compute band power using butterworth bandpass + mean squared."""
    nyq = sr / 2
    low_n = max(0.5, low) / nyq
    high_n = min(nyq - 0.5, high) / nyq
    if low_n >= high_n:
        return LOG_EPS
    b, a = scipy_signal.butter(4, [low_n, high_n], btype="band")
    try:
        filtered = scipy_signal.filtfilt(b, a, signal)
        return np.mean(filtered ** 2) + LOG_EPS
    except Exception:
        return LOG_EPS


def extract_features(data: np.ndarray, sample_rate: float = 256) -> np.ndarray:
    """
    Extract 50 features from EEG (4 ch) matching Eeg_data.csv.
    data: (n_channels, n_samples), n_channels >= 4.
    Returns shape (50,) for ch0-ch3 features + ch4 zeros.
    """
    n_ch = min(4, data.shape[0])
    features = []

    for ch in range(n_ch):
        ch_data = data[ch, :].astype(np.float64)
        ch_data = ch_data[np.isfinite(ch_data)]
        if len(ch_data) < 10:
            features.extend([0.0, 0.0, 0.0] + [CH4_FILL] * 7)
            continue

        mean = np.mean(ch_data)
        std = np.std(ch_data)
        if std < 1e-12:
            std = 1e-12
        rng = np.ptp(ch_data)

        delta = _bandpower(ch_data, BANDS["delta"][0], BANDS["delta"][1], sample_rate)
        theta = _bandpower(ch_data, BANDS["theta"][0], BANDS["theta"][1], sample_rate)
        alpha = _bandpower(ch_data, BANDS["alpha"][0], BANDS["alpha"][1], sample_rate)
        beta = _bandpower(ch_data, BANDS["beta"][0], BANDS["beta"][1], sample_rate)
        gamma = _bandpower(ch_data, BANDS["gamma"][0], BANDS["gamma"][1], sample_rate)

        log_delta = np.log(delta)
        log_theta = np.log(theta)
        log_alpha = np.log(alpha)
        log_beta = np.log(beta)
        log_gamma = np.log(gamma)
        log_beta_alpha = np.log(beta / alpha + LOG_EPS)
        log_theta_alpha = np.log(theta / alpha + LOG_EPS)

        features.extend([
            mean, std, rng,
            log_delta, log_theta, log_alpha, log_beta, log_gamma,
            log_beta_alpha, log_theta_alpha,
        ])

    # ch4: pad with zeros and log_fills (Muse has 4 ch, model expects 50 features)
    features.extend([
        0.0, 0.0, 0.0,
        CH4_FILL, CH4_FILL, CH4_FILL, CH4_FILL, CH4_FILL,
        0.0, 0.0,
    ])

    return np.array(features[:50], dtype=np.float64)
