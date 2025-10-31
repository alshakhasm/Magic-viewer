#!/bin/bash

# Kill Magic Viewer App - Bash Script
# Quick way to terminate the app with multiple fallback methods

PROJECT_DIR="/Users/Mohammad/Documents/app development folder /Magic viewer"
cd "$PROJECT_DIR" || exit 1

echo "� Killing Magic Viewer..."
echo ""

# Method 1: Try Python-based kill (most reliable)
echo "Method 1: Using Python process manager..."
if [ -f "kill_app.py" ]; then
    source .venv/bin/activate 2>/dev/null
    python kill_app.py 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "✅ Successfully terminated via Python"
        exit 0
    fi
fi

# Method 2: Kill by specific process names
echo ""
echo "Method 2: Using pgrep and kill..."
for pattern in "test_ui.py" "test_dicom_viewer.py" "test_modern.py"; do
    pids=$(pgrep -f "$pattern" 2>/dev/null)
    if [ -n "$pids" ]; then
        echo "Found PIDs for $pattern: $pids"
        echo "$pids" | xargs kill -TERM 2>/dev/null
        sleep 0.5
        echo "$pids" | xargs kill -9 2>/dev/null
    fi
done

# Method 3: Kill all Python processes (last resort)
echo ""
echo "Method 3: Checking for remaining processes..."
if pgrep -f "test_ui\|test_dicom" > /dev/null 2>&1; then
    echo "⚠️  Some processes still running, force killing all test processes..."
    killall -9 python 2>/dev/null || true
    sleep 1
fi

echo ""
echo "✅ Cleanup complete"
