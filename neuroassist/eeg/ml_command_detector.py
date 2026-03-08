"""ML-based EEG command detector using trained clench classifier."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Tuple

import numpy as np

from neuroassist.core.events import EEGCommand

from .feature_extractor import extract_features

logger = logging.getLogger(__name__)

# Default paths (backend/)
DEFAULT_MODEL_DIR = Path(__file__).resolve().parents[2] / "backend"
MODEL_PATH = DEFAULT_MODEL_DIR / "eeg_model.pkl"
SCALER_PATH = DEFAULT_MODEL_DIR / "eeg_scaler.pkl"


class MLCommandDetector:
    """
    Detect clench vs normal from EEG using trained RandomForest.
    Clench (1) -> CONFIRM_SELECTION, Normal (0) -> NONE.
    """

    def __init__(
        self,
        model_path: Path | None = None,
        scaler_path: Path | None = None,
        sample_rate: float = 256,
        cooldown_samples: int = 64,
    ):
        self._model = None
        self._scaler = None
        self._sample_rate = sample_rate
        self._cooldown = cooldown_samples
        self._cooldown_counter = 0
        self._last_state: str = "normal"

        mp = model_path or MODEL_PATH
        sp = scaler_path or SCALER_PATH
        if mp.exists() and sp.exists():
            try:
                import joblib

                self._model = joblib.load(mp)
                self._scaler = joblib.load(sp)
                logger.info("ML clench detector loaded from %s", mp)
            except Exception as e:
                logger.warning("Failed to load ML model: %s", e)
        else:
            logger.warning("ML model not found at %s (or scaler at %s)", mp, sp)

    @property
    def is_loaded(self) -> bool:
        return self._model is not None and self._scaler is not None

    def process(
        self,
        data: np.ndarray,
        sample_rate: float | None = None,
    ) -> Tuple[EEGCommand, float, str]:
        """
        data: (n_channels, n_samples), typically 4 ch from signal buffer.
        Returns (command, confidence, state) where state is "clench" or "normal".
        """
        sr = sample_rate or self._sample_rate
        if not self.is_loaded or data.size == 0:
            return EEGCommand.NONE, 0.0, "normal"

        if self._cooldown_counter > 0:
            self._cooldown_counter -= 1
            return EEGCommand.NONE, 0.0, self._last_state

        # Need enough samples (e.g. 1+ second for band powers)
        if data.shape[1] < 128:
            return EEGCommand.NONE, 0.0, "normal"

        try:
            features = extract_features(data, sr)
            features = features.reshape(1, -1)
            scaled = self._scaler.transform(features)
            pred = self._model.predict(scaled)[0]
            proba = self._model.predict_proba(scaled)[0]
            conf = float(np.max(proba))
        except Exception as e:
            logger.debug("ML inference failed: %s", e)
            return EEGCommand.NONE, 0.0, "normal"

        # 0 = Normal, 1 = Clenching
        if pred == 1:
            self._last_state = "clench"
            self._cooldown_counter = self._cooldown
            return EEGCommand.CONFIRM_SELECTION, conf, "clench"
        self._last_state = "normal"
        return EEGCommand.NONE, 0.0, "normal"
