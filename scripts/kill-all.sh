#!/bin/bash
# Kill Wall-eVN-related processes: backend, frontend, muselsl

echo "Stopping Wall-eVN processes..."

# Backend (uvicorn)
pkill -f "uvicorn.*backend.main" 2>/dev/null && echo "  Stopped backend" || true

# Frontend (vite dev server)
pkill -f "vite" 2>/dev/null && echo "  Stopped frontend" || true

# muselsl stream
pkill -f "muselsl stream" 2>/dev/null && echo "  Stopped muselsl" || true

echo "Done."
