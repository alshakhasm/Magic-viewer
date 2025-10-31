#!/usr/bin/env python3
"""
Test script for DICOM Viewer UI
Professional DICOM medical imaging viewer with multi-plane display
"""

import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication
from magic_viewer.ui_dicom_viewer import DicomViewerUI


def main():
    """Launch DICOM Viewer"""
    app = QApplication(sys.argv)
    
    print("🏥 Launching Magic Viewer - DICOM Professional...")
    print("📦 Professional Medical Imaging Interface")
    print("🎯 Features: Multi-plane view, Window/Level, Bookmarks, Measurements")
    print()
    
    viewer = DicomViewerUI()
    viewer.show()
    
    print("✅ DICOM Viewer Loaded Successfully!")
    print("📍 Left Panel: File operations, Patient info, Controls")
    print("🖼️  Center: Multi-plane DICOM viewer (Axial, Sagittal, Coronal)")
    print("📊 Right Panel: Bookmarks, Measurements, Series list")
    print("🚀 Ready to load DICOM series - Click '📁 Load DICOM Series'")
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
