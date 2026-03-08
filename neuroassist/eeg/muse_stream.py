"""Muse 2 streaming via muselsl + pylsl."""
from __future__ import annotations

import logging
import subprocess
import sys
import threading
import time
from typing import Callable

import numpy as np

logger = logging.getLogger(__name__)

try:
    import pylsl
    HAS_PYLSL = True
except ImportError:
    pylsl = None  # type: ignore
    HAS_PYLSL = False

try:
    import muselsl  # noqa: F401
    HAS_MUSELSL = True
except ImportError:
    HAS_MUSELSL = False

# Subprocess handle for muselsl stream (killed on shutdown)
_muselsl_process: subprocess.Popen | None = None


def start_muse_stream_subprocess() -> subprocess.Popen | None:
    """Start muselsl stream as subprocess. Finds and connects to MUSE 2 via Bluetooth."""
    global _muselsl_process
    if _muselsl_process is not None and _muselsl_process.poll() is None:
        return _muselsl_process
    try:
        _muselsl_process = subprocess.Popen(
            [sys.executable, "-m", "muselsl", "stream"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        logger.info("Started muselsl stream subprocess")
        return _muselsl_process
    except FileNotFoundError:
        logger.error("muselsl not found; pip install muselsl pylsl")
        return None
    except Exception as e:
        logger.exception("Failed to start muselsl stream: %s", e)
        return None


def stop_muse_stream_subprocess() -> None:
    """Kill muselsl stream subprocess."""
    global _muselsl_process
    if _muselsl_process is not None:
        _muselsl_process.terminate()
        try:
            _muselsl_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            _muselsl_process.kill()
        _muselsl_process = None
        logger.info("Stopped muselsl stream subprocess")


def wait_for_muse_stream(stream_name: str = "Muse", timeout_sec: float = 60.0) -> bool:
    """Wait for Muse LSL stream to appear. Returns True when found."""
    if not HAS_PYLSL:
        return False
    # If we started muselsl subprocess, give it time to scan Bluetooth
    if _muselsl_process is not None and _muselsl_process.poll() is None:
        time.sleep(5)
    else:
        time.sleep(2)
    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        streams = pylsl.resolve_streams(wait_time=2.0)
        for s in streams:
            if stream_name.lower() in s.name().lower():
                return True
        time.sleep(0.5)
    return False


class MuseStream:
    """Streams EEG from Muse 2 via muselsl/pylsl."""

    def __init__(
        self,
        stream_name: str = "Muse",
        sample_rate: int = 256,
        on_samples: Callable[[np.ndarray], None] | None = None,
    ):
        self._stream_name = stream_name
        self._sample_rate = sample_rate
        self._on_samples = on_samples
        self._inlet = None
        self._running = False
        self._thread: threading.Thread | None = None

    def set_callback(self, cb: Callable[[np.ndarray], None]) -> None:
        """Set callback for incoming samples (API-compatible with MockMuseStream)."""
        self._on_samples = cb

    def connect(self) -> bool:
        """Resolve LSL stream and connect. Returns True on success."""
        if not HAS_PYLSL:
            logger.error("pylsl not installed")
            return False
        streams = pylsl.resolve_streams(wait_time=5.0)
        for s in streams:
            if self._stream_name.lower() in s.name().lower():
                self._inlet = pylsl.StreamInlet(s)
                logger.info("Connected to Muse stream: %s", s.name())
                return True
        logger.warning("No Muse stream found; run muselsl stream first")
        return False

    def start_streaming(self) -> bool:
        """Start background thread to pull samples."""
        if not self._inlet:
            if not self.connect():
                return False
        self._running = True
        self._thread = threading.Thread(target=self._stream_loop, daemon=True)
        self._thread.start()
        return True

    def stop_streaming(self) -> None:
        """Stop streaming thread."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None

    def _stream_loop(self) -> None:
        """Background loop pulling samples from LSL."""
        while self._running and self._inlet:
            try:
                chunk, timestamps = self._inlet.pull_chunk(timeout=0.1)
                if chunk and self._on_samples:
                    arr = np.asarray(chunk, dtype=np.float32)
                    if arr.ndim == 2:
                        # pylsl returns (samples, channels); we need (channels, samples)
                        if arr.shape[0] < arr.shape[1]:
                            samples = arr[:4]  # (channels, samples), take first 4 ch
                        else:
                            samples = arr.T[:4]  # (channels, samples)
                    else:
                        samples = np.atleast_2d(arr)[:4]
                    if samples.size > 0:
                        self._on_samples(samples)
            except Exception as e:
                if self._running:
                    logger.exception("Stream error: %s", e)

    @property
    def is_connected(self) -> bool:
        return self._inlet is not None


class MockMuseStream:
    """Generates synthetic EEG for testing without Muse hardware."""

    def __init__(self, sample_rate: int = 256):
        self._sample_rate = sample_rate
        self._running = False
        self._on_samples: Callable[[np.ndarray], None] | None = None
        self._thread: threading.Thread | None = None

    def set_callback(self, cb: Callable[[np.ndarray], None]) -> None:
        self._on_samples = cb

    def connect(self) -> bool:
        return True

    def start_streaming(self) -> bool:
        self._running = True
        self._thread = threading.Thread(target=self._mock_loop, daemon=True)
        self._thread.start()
        return True

    def stop_streaming(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None

    def _mock_loop(self) -> None:
        import time
        n_channels = 4
        chunk_samples = 32
        dt = chunk_samples / self._sample_rate
        while self._running and self._on_samples:
            data = np.random.randn(n_channels, chunk_samples).astype(np.float32) * 0.001
            self._on_samples(data)
            time.sleep(dt)

    @property
    def is_connected(self) -> bool:
        return True
