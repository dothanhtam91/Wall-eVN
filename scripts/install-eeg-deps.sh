#!/bin/bash
# Install MUSE 2 dependencies (pylsl, muselsl) for Wall-eVN.
# On Mac, xcode-select --install may be required first if build fails.

set -e
cd "$(dirname "$0")/.."
VENV="${VENV:-.venv}"
PIP="$VENV/bin/pip"

if [ ! -f "$PIP" ]; then
  echo "Virtual env not found. Create with: python -m venv .venv"
  exit 1
fi

# Check for compiler (needed for pyobjc on Mac)
if [ "$(uname)" = "Darwin" ] && ! xcrun -find clang 2>/dev/null; then
  echo "No C compiler found. Install Xcode Command Line Tools:"
  echo "  xcode-select --install"
  echo ""
  echo "Then run this script again."
  exit 1
fi

echo "Upgrading pip..."
"$PIP" install -q --upgrade pip

echo "Installing pylsl..."
"$PIP" install pylsl

echo "Installing muselsl..."
"$PIP" install muselsl

echo "Done. MUSE 2 dependencies installed."
