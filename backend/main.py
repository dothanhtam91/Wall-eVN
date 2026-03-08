"""FastAPI backend for Wall-eVN web app."""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import sys
from pathlib import Path

# Add project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from contextlib import asynccontextmanager

import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from neuroassist.calibration.table_map import TableMap
from neuroassist.core.events import EEGCommand, SystemState
from neuroassist.core.state_machine import StateMachine
from neuroassist.eeg.command_detector import CommandDetector, KeyboardCommandSource
from neuroassist.eeg.ml_command_detector import MLCommandDetector
from neuroassist.eeg.muse_stream import (
    MuseStream,
    start_muse_stream_subprocess,
    stop_muse_stream_subprocess,
    wait_for_muse_stream,
)
from neuroassist.eeg.signal_buffer import SignalBuffer
from neuroassist.robot.arm_interface import MockRobotArm
from neuroassist.robot.pick_sequence import PickSequence
from neuroassist.robot.safety import SafetyController
from neuroassist.vision.camera import Camera
from neuroassist.vision.object_detector import ObjectDetector, PlaceholderDetector
from neuroassist.vision.overlay import draw_objects

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global app state
_app_state: dict | None = None
_emergency_stop: bool = False


def load_config() -> dict:
    config_path = PROJECT_ROOT / "config.json"
    if not config_path.exists():
        logger.warning("config.json not found, using defaults")
        return {}
    try:
        with open(config_path) as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        logger.error("Failed to load config: %s", e)
        return {}


def _init_app_state() -> dict:
    cfg = load_config()
    cam_cfg = cfg.get("camera", {})
    robot_cfg = cfg.get("robot", {})
    eeg_cfg = cfg.get("eeg", {})

    camera = Camera(
        index=cam_cfg.get("index", 0),
        width=cam_cfg.get("width", 640),
        height=cam_cfg.get("height", 480),
        fps=cam_cfg.get("fps", 30),
    )
    camera_opened = camera.open()
    detector = PlaceholderDetector() if not camera_opened else ObjectDetector()

    arm = MockRobotArm(robot_cfg)
    arm.connect()
    safety = SafetyController(
        workspace_x_min=robot_cfg.get("workspace_x_min", -300),
        workspace_x_max=robot_cfg.get("workspace_x_max", 300),
        workspace_y_min=robot_cfg.get("workspace_y_min", -300),
        workspace_y_max=robot_cfg.get("workspace_y_max", 300),
        workspace_z_min=robot_cfg.get("workspace_z_min", 0),
        workspace_z_max=robot_cfg.get("workspace_z_max", 400),
        max_speed=robot_cfg.get("max_speed", 100),
        idle_timeout_seconds=robot_cfg.get("idle_timeout_seconds", 60),
    )
    pick_sequence = PickSequence(
        arm, safety,
        approach_height=robot_cfg.get("approach_height", 150),
        pick_height=robot_cfg.get("pick_height", 30),
    )

    cal_path = PROJECT_ROOT / "neuroassist" / "calibration" / "calibration_points.json"
    table_map = TableMap(cal_path, frame_width=cam_cfg.get("width", 640), frame_height=cam_cfg.get("height", 480))


    ml_detector = MLCommandDetector(
        sample_rate=eeg_cfg.get("sample_rate", 256),
    )
    command_detector = CommandDetector(
        blink_threshold=eeg_cfg.get("blink_threshold", 0.5),
        clench_threshold=eeg_cfg.get("clench_threshold", 0.5),
    )
    keyboard_source = KeyboardCommandSource()
    eeg_state_holder: dict = {"value": "normal"}
    signal_buffer = SignalBuffer(
        eeg_cfg.get("sample_rate", 256),
        eeg_cfg.get("buffer_seconds", 2.0),
    )

    stream_name = eeg_cfg.get("stream_name", "Muse")
    eeg_stream = MuseStream(
        stream_name=stream_name,
        sample_rate=eeg_cfg.get("sample_rate", 256),
    )

    events: list[str] = []

    def on_state_change(state: SystemState):
        if state == SystemState.EXECUTING_PICK:
            obj = state_machine.get_selected_object()
            if obj and "center" in obj:
                cx, cy = obj["center"]
                rx, ry = table_map.pixel_to_robot(cx, cy)
                success = pick_sequence.run(rx, ry)
                state_machine.pick_complete(success)
                events.append("Pick successful" if success else "Pick failed")

    state_machine = StateMachine(on_state_change=on_state_change)
    state_machine.enter_detecting()

    def on_eeg_samples(samples):
        try:
            signal_buffer.push(samples)
            data = signal_buffer.get_data()
            if data.size > 0:
                if ml_detector.is_loaded:
                    cmd, conf, state = ml_detector.process(
                        data, sample_rate=eeg_cfg.get("sample_rate", 256)
                    )
                    eeg_state_holder["value"] = state
                else:
                    ch0 = data[0, :] if data.ndim > 1 else data
                    cmd, conf = command_detector.process(ch0)
                    eeg_state_holder["value"] = "clench" if cmd == EEGCommand.CONFIRM_SELECTION else "normal"
                if cmd != EEGCommand.NONE:
                    state_machine.apply_eeg_command(cmd)
                    events.append(f"EEG command: {cmd.value}")
        except Exception as e:
            logger.exception("EEG callback error: %s", e)

    eeg_stream.set_callback(on_eeg_samples)
    eeg_stream.start_streaming()

    return {
        "config": cfg,
        "camera": camera,
        "detector": detector,
        "arm": arm,
        "safety": safety,
        "state_machine": state_machine,
        "pick_sequence": pick_sequence,
        "table_map": table_map,
        "keyboard_source": keyboard_source,
        "eeg_stream": eeg_stream,
        "signal_buffer": signal_buffer,
        "events": events,
        "eeg_state_holder": eeg_state_holder,
        "ml_detector": ml_detector,
    }


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _app_state
    _app_state = _init_app_state()
    logger.info("Wall-eVN backend ready")
    yield
    s = _app_state
    if s:
        s["eeg_stream"].stop_streaming()
        stop_muse_stream_subprocess()
        s["camera"].close()
        s["arm"].disconnect()
    _app_state = None


app = FastAPI(title="Wall-eVN", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_frame_base64() -> str | None:
    s = _app_state
    if not s:
        return None
    cam = s["camera"]
    detector = s["detector"]
    sm = s["state_machine"]
    if cam.is_opened:
        ok, frame = cam.read()
        if ok and frame is not None:
            objects = detector.detect(frame)
            sm.set_objects(objects)
            frame = draw_objects(frame, objects, sm.selected_index)
    else:
        w = s["config"].get("camera", {}).get("width", 640)
        h = s["config"].get("camera", {}).get("height", 480)
        frame = np.zeros((h, w, 3), dtype=np.uint8)
        frame[:] = (18, 18, 22)
        objects = detector.detect(frame)
        sm.set_objects(objects)
        frame = draw_objects(frame, objects, sm.selected_index)
    _, buf = cv2.imencode(".jpg", frame)
    return base64.b64encode(buf).decode()


@app.get("/api/status")
def get_status():
    global _emergency_stop
    s = _app_state
    if not s:
        return {"state": "init", "objects": [], "selected_index": -1, "robot_connected": False, "eeg_connected": False, "camera_connected": False, "pipeline": "idle", "eeg_state": "normal", "eeg_ml_loaded": False}
    if _emergency_stop:
        eeg_state = s.get("eeg_state_holder", {}).get("value", "normal")
        return {
            "state": "emergency_stop",
            "objects": s["state_machine"].objects,
            "selected_index": s["state_machine"].selected_index,
            "selected_object": s["state_machine"].get_selected_object(),
            "robot_connected": s["arm"].is_connected,
            "eeg_connected": s["eeg_stream"].is_connected if s["eeg_stream"] else False,
            "camera_connected": s["camera"].is_opened,
            "pipeline": "stopped",
            "eeg_state": eeg_state,
            "eeg_ml_loaded": s.get("ml_detector") and getattr(s["ml_detector"], "is_loaded", False),
        }
    sm = s["state_machine"]
    obj = sm.get_selected_object()
    pipeline = "idle"
    if sm.state == SystemState.EXECUTING_PICK:
        pipeline = "active"
    elif sm.state == SystemState.SUCCESS:
        pipeline = "success"
    elif sm.state == SystemState.ERROR:
        pipeline = "error"
    elif sm.state in (SystemState.TARGET_SELECTED, SystemState.WAITING_CONFIRMATION):
        pipeline = "waiting"
    eeg_state = s.get("eeg_state_holder", {}).get("value", "normal")
    return {
        "state": sm.state.value,
        "objects": sm.objects,
        "selected_index": sm.selected_index,
        "selected_object": obj,
        "robot_connected": s["arm"].is_connected,
        "eeg_connected": s["eeg_stream"].is_connected if s["eeg_stream"] else False,
        "camera_connected": s["camera"].is_opened,
        "pipeline": pipeline,
        "eeg_state": eeg_state,
        "eeg_ml_loaded": s.get("ml_detector") and getattr(s["ml_detector"], "is_loaded", False),
    }


@app.get("/api/eeg/signal")
def eeg_signal_endpoint():
    """Return current EEG channel 0 data for live display (downsampled to ~120 points)."""
    s = _app_state
    if not s:
        return {"signal": [], "debug": "no_state"}
    if not s.get("signal_buffer"):
        return {"signal": [], "debug": "no_buffer"}
    if not s["eeg_stream"].is_connected:
        return {"signal": [], "debug": "disconnected"}
    buf = s["signal_buffer"]
    raw = buf.get_data()
    if raw.size == 0:
        return {"signal": [], "debug": "buffer_empty", "buffer_size": buf.size}
    ch0 = raw[0, :] if raw.ndim > 1 else raw
    n = len(ch0)
    if n < 2:
        return {"signal": [], "debug": "too_few_samples"}
    step = max(1, n // 120)
    out = ch0[::step].tolist()
    return {"signal": out, "debug": f"ok_n={n}"}


@app.get("/api/eeg/status")
def eeg_status():
    """Check EEG dependencies and connection status."""
    from neuroassist.eeg.muse_stream import HAS_PYLSL, HAS_MUSELSL

    s = _app_state
    return {
        "pylsl": HAS_PYLSL,
        "muselsl": HAS_MUSELSL,
        "connected": s["eeg_stream"].is_connected if s else False,
        "ready": HAS_PYLSL,  # Can connect to LSL stream (manual or auto)
    }


@app.post("/api/eeg/connect")
def connect_eeg():
    """Connect to MUSE 2 LSL stream. If muselsl is installed, starts it automatically. Otherwise connects to existing stream from manual muselsl stream."""
    from neuroassist.eeg.muse_stream import HAS_PYLSL, HAS_MUSELSL

    s = _app_state
    if not s:
        return {"ok": False, "connected": False, "error": "Backend not ready"}
    eeg_stream = s["eeg_stream"]
    if eeg_stream.is_connected:
        return {"ok": True, "connected": True}
    if not HAS_PYLSL:
        return {
            "ok": False,
            "connected": False,
            "error": "Install: pip install pylsl",
        }
    cfg = s["config"]
    stream_name = cfg.get("eeg", {}).get("stream_name", "Muse")

    # Try to start muselsl stream if installed (auto-connect via Bluetooth)
    if HAS_MUSELSL:
        proc = start_muse_stream_subprocess()
        if proc is None:
            return {"ok": False, "connected": False, "error": "Could not start muselsl stream"}
    else:
        # muselsl not installed - wait for user to run it manually
        pass

    if not wait_for_muse_stream(stream_name):
        return {
            "ok": False,
            "connected": False,
            "error": "MUSE 2 stream not found. Run 'muselsl stream' in a terminal (from conda if pip install failed), wear headset, enable Bluetooth, then Retry.",
        }
    if eeg_stream.start_streaming():
        s["events"].append("MUSE 2 connected")
        return {"ok": True, "connected": True}
    return {"ok": False, "connected": False, "error": "Failed to start streaming"}


@app.post("/api/emergency_stop")
def emergency_stop():
    global _emergency_stop
    _emergency_stop = True
    s = _app_state
    if s:
        s["events"].append("EMERGENCY STOP ACTIVATED")
        s["safety"].emergency_stop()
    return {"ok": True}


@app.post("/api/reset_system")
def reset_system():
    global _emergency_stop
    _emergency_stop = False
    s = _app_state
    if s:
        s["safety"].reset_emergency_stop()
        s["state_machine"].enter_detecting()
        s["events"].append("System reset")
    return {"ok": True}


@app.post("/api/command")
def post_command(cmd: str = ""):
    s = _app_state
    if not s:
        return {"ok": False}
    cmd_str = cmd or ""
    cmds = {"next": EEGCommand.NEXT_OBJECT, "prev": EEGCommand.PREVIOUS_OBJECT, "confirm": EEGCommand.CONFIRM_SELECTION}
    c = cmds.get(cmd_str.lower())
    if c:
        s["keyboard_source"].set_command(c)
        s["events"].append(f"Command: {cmd_str}")
        return {"ok": True}
    return {"ok": False}


@app.get("/api/events")
def get_events():
    s = _app_state
    return {"events": s["events"] if s else []}


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    cfg = _app_state["config"]
    rate_ms = cfg.get("ui", {}).get("refresh_rate_ms", 80)
    rate_sec = rate_ms / 1000.0

    try:
        while True:
            frame_b64 = get_frame_base64()
            status = get_status()
            # Add EEG signal for live monitor (ch0, downsampled to ~120 points)
            eeg_signal: list[float] = []
            s = _app_state
            if s and s.get("signal_buffer") and s["eeg_stream"].is_connected:
                buf = s["signal_buffer"]
                raw = buf.get_data()
                if raw.size > 0:
                    ch0 = raw[0, :] if raw.ndim > 1 else raw
                    n = len(ch0)
                    if n > 1:
                        step = max(1, n // 120)
                        eeg_signal = ch0[::step].tolist()
            data = {"frame": frame_b64, "status": status, "eeg_signal": eeg_signal}
            await ws.send_json(data)
            await asyncio.sleep(rate_sec)
    except Exception as e:
        logger.warning("WebSocket closed: %s", e)


# Serve React frontend in production (after build)
frontend_dist = PROJECT_ROOT / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")


if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
