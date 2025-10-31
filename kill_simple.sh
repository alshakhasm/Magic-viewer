#!/bin/bash

# Ultra Simple Kill Script - No complex commands
# Just uses basic system tools

PROJECT_DIR="/Users/Mohammad/Documents/app development folder /Magic viewer"

echo "Killing Magic Viewer..."

# Use ps and grep to find processes
ps aux | grep -E "test_dicom_viewer|test_ui" | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null

echo "Done"
