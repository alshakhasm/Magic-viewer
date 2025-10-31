#!/bin/bash

# Magic Viewer Shell Functions
# Add these to your ~/.bash_profile or ~/.zshrc for easy access

# Navigate to Magic Viewer directory
mvdir() {
    cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
}

# Activate Magic Viewer environment
mvenv() {
    cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
    source .venv/bin/activate
    echo "✅ Magic Viewer environment activated"
}

# Kill all Magic Viewer instances
mvkill() {
    echo "🛑 Killing Magic Viewer..."
    killall -9 python 2>/dev/null
    sleep 0.5
    echo "✅ Magic Viewer terminated"
}

# Launch main UI
mvui() {
    cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
    mvkill
    source .venv/bin/activate
    echo "🎨 Launching Magic Viewer UI..."
    python test_ui.py &
}

# Launch DICOM viewer
mvdicom() {
    cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
    mvkill
    source .venv/bin/activate
    echo "🏥 Launching DICOM Viewer..."
    python test_dicom_viewer.py &
}

# Kill and restart DICOM viewer
mvrestart() {
    cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
    mvkill
    sleep 1
    source .venv/bin/activate
    echo "🔄 Restarting..."
    python test_dicom_viewer.py &
}

# Quick shortcut - just type 'mvcmd' to see all commands
mvcmd() {
    echo "📋 Magic Viewer Commands:"
    echo ""
    echo "  mvdir       - Go to Magic Viewer directory"
    echo "  mvenv       - Activate Magic Viewer environment"
    echo "  mvkill      - Kill all running instances"
    echo "  mvui        - Launch main UI"
    echo "  mvdicom     - Launch DICOM Viewer"
    echo "  mvrestart   - Kill and restart DICOM Viewer"
    echo ""
}

echo "✅ Magic Viewer functions loaded!"
echo "Type 'mvcmd' to see all available commands"
