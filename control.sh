#!/bin/bash

# Magic Viewer Control Script
# Easy launcher and killer for the app

PROJECT_DIR="/Users/Mohammad/Documents/app development folder /Magic viewer"

show_menu() {
    echo ""
    echo "╔════════════════════════════════════════╗"
    echo "║     Magic Viewer - Control Panel       ║"
    echo "╚════════════════════════════════════════╝"
    echo ""
    echo "1) Launch General Viewer UI (test_ui.py)"
    echo "2) Launch DICOM Viewer (test_dicom_viewer.py)"
    echo "3) Kill All Instances"
    echo "4) Check Running Processes"
    echo "5) Exit"
    echo ""
    read -p "Select option (1-5): " choice
    echo ""
}

launch_general_ui() {
    echo "🎨 Launching General Viewer..."
    cd "$PROJECT_DIR" || return
    source .venv/bin/activate
    python test_ui.py &
    echo "✅ Started in background (PID: $!)"
}

launch_dicom_viewer() {
    echo "🏥 Launching DICOM Viewer..."
    cd "$PROJECT_DIR" || return
    source .venv/bin/activate
    python test_dicom_viewer.py &
    echo "✅ Started in background (PID: $!)"
}

kill_all() {
    echo "🔴 Killing all instances..."
    cd "$PROJECT_DIR" || return
    source .venv/bin/activate
    python kill_app.py
}

check_processes() {
    echo "📊 Running Magic Viewer processes:"
    echo ""
    pgrep -af "test_ui\.py|test_dicom_viewer\.py" || echo "  (none found)"
    echo ""
}

while true; do
    show_menu
    
    case $choice in
        1)
            launch_general_ui
            ;;
        2)
            launch_dicom_viewer
            ;;
        3)
            kill_all
            ;;
        4)
            check_processes
            ;;
        5)
            echo "👋 Goodbye!"
            exit 0
            ;;
        *)
            echo "❌ Invalid option"
            ;;
    esac
done
