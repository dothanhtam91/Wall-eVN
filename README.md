# Wall-eVN

Shared-autonomy robotics: EEG + vision + robot control.

## Quick Start

```bash
cd "/Users/dothanhtam91/Desktop/PROJECT /Wall-eVN"

# Terminal 1 – Backend
.venv/bin/python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

# Terminal 2 – Frontend
cd frontend && npm install && npm run dev
```

Open **http://localhost:5173**

---

## First-Time Setup

### 1. Python Environment

```bash
cd "/Users/dothanhtam91/Desktop/PROJECT /Wall-eVN"
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### 2. Frontend

```bash
cd frontend && npm install
```

### 3. MUSE 2 (EEG) Optional

See [docs/MUSE2_SETUP.md](docs/MUSE2_SETUP.md). Summary:

- `pip install pylsl` (required)
- `pip install muselsl` or use conda (see docs)
- Run `muselsl stream` before connecting in the app

### 4. Configuration

Edit `config.json` if needed (camera index, robot IP, etc.). Defaults work for development.

---

## Full Workflow

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for the complete end-to-end guide.

---

## Run

| Terminal | Command |
|----------|---------|
| **Backend** | `.venv/bin/python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000` |
| **Frontend** | `cd frontend && npm run dev` |
| **MUSE stream** (optional) | `muselsl stream` or `conda activate muse && muselsl stream` |

### Stop All

```bash
./scripts/kill-all.sh
```

---

## App Flow

1. **Landing** → Click "Watch Demo"
2. **Setup** (4 steps): Robot → Eye Tracking → MUSE 2 → Calibration
3. **Main dashboard**: Camera, EEG monitor, pipeline, event log

### Controls

- **Enter** – Confirm selection
- **A** – Previous object
- **D** – Next object
- **E-Stop** – Emergency stop (header)

---

## Project Structure

| Path | Description |
|------|-------------|
| `backend/` | FastAPI server, REST & WebSocket |
| `frontend/` | React + Vite UI |
| `neuroassist/` | EEG, vision, robot, calibration |
| `scripts/` | `kill-all.sh`, `install-eeg-deps.sh` |
| `docs/` | MUSE2_SETUP, WORKFLOW |
| `config.json` | Camera, robot, EEG, UI settings |

---

## Missing / TODO

- **config.json** – Copy from `config.json.example` if absent: `cp config.json.example config.json`
- **Calibration** – `neuroassist/calibration/calibration_points.json` maps pixel → robot; tune for your workspace
- **Real robot** – Uses `MockRobotArm`; uncomment `xarm-python-sdk` in requirements for xArm
- **Camera** – Grant camera permission (Mac: System Preferences → Security & Privacy)
