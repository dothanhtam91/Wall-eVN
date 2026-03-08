# MUSE 2 Setup

## Quick start (works without muselsl in your venv)

1. **Install pylsl** (no compiler needed, has wheels):
   ```bash
   cd "/Users/dothanhtam91/Desktop/PROJECT /Wall-eVN"
   .venv/bin/pip install pylsl
   ```

2. **Install muselsl via conda** (avoids pyobjc compile errors):
   ```bash
   conda create -n muse python=3.11
   conda activate muse
   conda install -c conda-forge muselsl pylsl
   ```

3. **Start Wall-eVN:**
   ```bash
   # Terminal 1
   .venv/bin/python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
   # Terminal 2
   cd frontend && npm run dev
   ```
   Open http://localhost:5173

4. **Connect MUSE 2:**
   - Put on MUSE 2, turn it on, enable Bluetooth
   - In a **new terminal**: `conda activate muse` then `muselsl stream`
   - In the app Setup page Step 3, click **Connect** then **Retry**
   - Wall-eVN connects to the LSL stream from muselsl

## Alternative: muselsl in your project venv

If `pip install muselsl` fails with "Cannot locate a working compiler":

```bash
xcode-select --install
```

Then: `.venv/bin/pip install pylsl muselsl`

## Kill all Wall-eVN processes

```bash
./scripts/kill-all.sh
```

Or manually: `pkill -f "uvicorn.*backend.main"` and `pkill -f "muselsl stream"`
