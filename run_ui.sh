#!/bin/bash

# Launch Magic Viewer - General UI
# Improved launcher with proper process handling

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Kill any existing instances first
echo "🧹 Cleaning up old instances..."
pkill -f "test_ui.py" 2>/dev/null
pkill -f "test_magic_viewer_app.py" 2>/dev/null
sleep 0.5

# Activate virtual environment
if [ -d ".venv" ] && [ -x ".venv/bin/python" ]; then
  VENV_PY="$(pwd)/.venv/bin/python"
else
  echo "⚠️  Virtual environment not found, using system python"
  VENV_PY="python3"
fi

echo "🎨 Launching Magic Viewer UI..."
"$VENV_PY" test_magic_viewer_app.py

# Cleanup on exit
echo "Shutting down..."
