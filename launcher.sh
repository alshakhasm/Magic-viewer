#!/bin/bash

# Magic Viewer - Smart Launcher & Killer
# Radical solution: Store PID and kill using saved PID

PROJECT_DIR="/Users/Mohammad/Documents/app development folder /Magic viewer"
PID_FILE="$PROJECT_DIR/.app_pid"

if [ "$1" = "kill" ]; then
    # KILL MODE
    echo "🔴 Killing Magic Viewer..."
    
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        echo "Found PID: $PID"
        
        # Try to kill the process
        if kill -9 "$PID" 2>/dev/null; then
            echo "✅ Process killed"
            rm -f "$PID_FILE"
        else
            echo "⚠️ Process might already be dead"
            rm -f "$PID_FILE"
        fi
    else
        echo "❌ No saved PID found"
        echo "Trying to find and kill manually..."
        ps aux | grep -E "test_magic_viewer_app|test_dicom_viewer|test_ui" | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null || true
    fi
    
elif [ "$1" = "run" ]; then
    # RUN MODE
    echo "🚀 Launching Magic Viewer..."
    cd "$PROJECT_DIR"
    
    # Use explicit venv python path to ensure dependencies are available
    VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"
    
    # Run in background and save PID
    "$VENV_PYTHON" test_magic_viewer_app.py > /dev/null 2>&1 &
    APP_PID=$!
    echo $APP_PID > "$PID_FILE"
    echo "✅ App launched with PID: $APP_PID"
    echo ""
    echo "To kill the app, run:"
    echo "  bash $0 kill"
    
else
    # DEFAULT: Show help
    cat << 'EOF'
╔════════════════════════════════════════════╗
║   Magic Viewer - Smart Manager             ║
╚════════════════════════════════════════════╝

Usage:
  bash launcher.sh run      # Launch the app
  bash launcher.sh kill     # Kill the app

Examples:
  bash launcher.sh run
  bash launcher.sh kill

EOF
fi
