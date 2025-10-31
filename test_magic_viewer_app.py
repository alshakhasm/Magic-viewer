#!/usr/bin/env python3
"""
Magic Viewer Main Launcher - Integrated App
Combines Library Browser and DICOM Viewer
"""

import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication
from magic_viewer.ui_main_app import MagicViewerApp


def main():
    """Launch Magic Viewer with Library and Viewer"""
    app = QApplication(sys.argv)
    
    print("🎬 Launching Magic Viewer - Medical Imaging Suite...")
    print("📚 Features: Library Browser + DICOM Viewer")
    print("💡 Start with Library Browser to load DICOM files")
    print()
    
    main_window = MagicViewerApp()
    main_window.show()
    
    print("✅ Magic Viewer Loaded Successfully!")
    print("📚 Tab 1: Library Browser - Browse and load files")
    print("👁️  Tab 2: DICOM Viewer - Multi-plane viewing")
    print("🚀 Ready to use!")
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
