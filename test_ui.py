#!/usr/bin/env python3
"""Compatibility launcher for Magic Viewer UI.

Historically this script spawned the old standalone UI. We now point it at the
integrated `MagicViewerApp` so existing docs and tooling keep working while only
the current UI runs.
"""

import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication
from magic_viewer.ui_main_app import MagicViewerApp


def main():
    """Launch Magic Viewer using the modern integrated app."""
    app = QApplication(sys.argv)
    
    print("🎨 Launching Magic Viewer (integrated app)...")
    print("📚 Library Browser + Viewer")
    print()
    
    window = MagicViewerApp()
    window.show()
    
    print("✅ Magic Viewer loaded successfully!")
    print("🚀 App is now running - interact with the window or close it to exit.")
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
