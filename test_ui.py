#!/usr/bin/env python3
"""
Quick test script to verify Magic Viewer UI with Spec Kit integration
"""

import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication
from magic_viewer.ui_modern import MagicViewerUI


def main():
    """Launch Magic Viewer UI test"""
    app = QApplication(sys.argv)
    
    print("🎨 Launching Magic Viewer with Modern UI...")
    print("📦 Modern Professional Dark Theme")
    print("🎯 Features: Professional sidebar, file operations, view presets, tools")
    print()
    
    viewer = MagicViewerUI()
    viewer.show()
    
    print("✅ UI Loaded Successfully!")
    print("📍 Sidebar: File operations, view presets, tools, filters, session management")
    print("🖼️  Viewer: 3D volume visualization area with menu bar")
    print("🚀 App is now running - interact with the window or close it to exit")
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
