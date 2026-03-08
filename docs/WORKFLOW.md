# Wall-eVN Workflow

End-to-end guide from setup to running the app.

---

## 1. Prerequisites

- **Python 3.9+** with venv
- **Node.js** (for frontend)
- **Mac**: Xcode Command Line Tools (`xcode-select --install`) if using muselsl in venv
- **MUSE 2** (optional): For EEG streaming

---

## 2. First-Time Setup

### 2.1 Clone / Open Project

```bash
cd "/Users/dothanhtam91/Desktop/PROJECT /Wall-eVN"
```

### 2.2 Python Backend

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### 2.3 MUSE 2 Dependencies (Optional)

**Option A – venv (needs compiler on Mac):**

```bash
./scripts/install-eeg-deps.sh
# Or: .venv/bin/pip install pylsl muselsl
```

**Option B – conda (no compiler):**

```bash
conda create -n muse python=3.11
conda activate muse
conda install -c conda-forge muselsl pylsl
```

At minimum: `.venv/bin/pip install pylsl` (required for LSL).

### 2.4 Frontend

```bash
cd frontend && npm install
```

---

## 3. Run Wall-eVN

### 3.1 Start Backend

```bash
cd "/Users/dothanhtam91/Desktop/PROJECT /Wall-eVN"
.venv/bin/python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Wait for: `Wall-eVN backend ready`

### 3.2 Start Frontend

```bash
cd "/Users/dothanhtam91/Desktop/PROJECT /Wall-eVN/frontend"
npm run dev
```

Open **http://localhost:5173**

### 3.3 MUSE 2 (If Using EEG)

1. Put on MUSE 2, turn on, enable Bluetooth
2. New terminal: `muselsl stream` (or `conda activate muse && muselsl stream`)
3. In app Setup Step 3, click **Connect** then **Retry**
4. EEG waveform appears on main dashboard when connected

---

## 4. App Flow

| Step | Screen | Actions |
|------|--------|---------|
| 1 | Landing | Click "Watch Demo" |
| 2 | Setup 1 | Robot – click "I've Connected Robot" |
| 3 | Setup 2 | Eye Tracking – click "I've Verified" |
| 4 | Setup 3 | MUSE 2 – **Connect** or **Skip for now** |
| 5 | Setup 4 | Calibration – complete training, click Finish |
| 6 | Main | Camera, EEG monitor, pipeline, controls |

---

## 5. Stop

```bash
./scripts/kill-all.sh
```

Or manually: stop uvicorn (Ctrl+C), stop vite (Ctrl+C), `pkill -f "muselsl stream"`.

---

## 6. Configuration

| File | Purpose |
|------|---------|
| `config.json` | Camera index, robot IP, EEG stream name, UI refresh |
| `neuroassist/calibration/calibration_points.json` | Pixel ↔ robot coordinate mapping |

---

## 7. Missing / Future

| Item | Status |
|------|--------|
| config.json | Exists; edit for your hardware |
| Calibration | Default 4-point map; tune for workspace |
| Real robot | MockRobotArm; add xarm-python-sdk for xArm |
| Camera | Grant permission; index 0 default |
| EEG waveform | Works when MUSE 2 connected and muselsl streaming |
