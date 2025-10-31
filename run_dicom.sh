#!/bin/bash

# Launch Magic Viewer - DICOM Professional
# Improved launcher with proper process handling

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Kill any existing instances first
echo "🧹 Cleaning up old instances..."
pkill -f "test_dicom_viewer.py" 2>/dev/null
sleep 0.5

# Activate virtual environment
source .venv/bin/activate

echo "🏥 Launching DICOM Viewer..."
python test_dicom_viewer.py

# Cleanup on exit
echo "Shutting down..."
