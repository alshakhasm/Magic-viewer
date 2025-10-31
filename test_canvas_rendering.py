#!/usr/bin/env python3
"""Test canvas pixmap rendering"""

import sys
sys.path.insert(0, '/Users/Mohammad/Documents/app development folder /Magic viewer')

from magic_viewer.ui_dicom_viewer import DicomViewerUI
from magic_viewer.loader import FileLoader
import numpy as np
from PySide6.QtWidgets import QApplication

# Initialize Qt app
app = QApplication.instance() or QApplication([])

# Create viewer
viewer = DicomViewerUI()

# Load test DICOM
test_file = '/Users/Mohammad/Desktop/Data/Series0001/1.2.840.113619.2.452.3.2831159884.966.1760590933.860.1'
data = FileLoader.load_volume(test_file)

print(f"✅ Loaded DICOM: shape={data.shape}")

# Simulate on_dicom_loaded
file_info = {'data': data, 'path': test_file}
viewer.on_dicom_loaded(file_info)

print("\n🔍 Checking canvas pixmaps...")

# Check if canvases have pixmaps
checks = [
    ("Axial canvas", viewer.axial_canvas),
    ("Sagittal canvas", viewer.sag_canvas),
    ("Coronal canvas", viewer.cor_canvas),
]

for name, canvas in checks:
    if canvas is not None:
        pixmap = canvas.pixmap()
        if pixmap is not None and not pixmap.isNull():
            print(f"✅ {name}: {pixmap.width()}x{pixmap.height()}")
        else:
            print(f"⚠️ {name}: No pixmap or null pixmap")
    else:
        print(f"❌ {name}: Canvas is None")

print("\n📊 Grid canvas check...")
print(f"Grid canvases count: {len(viewer.grid_canvases)}")
for i, canvas in enumerate(viewer.grid_canvases):
    if canvas is not None:
        pixmap = canvas.pixmap()
        if pixmap is not None and not pixmap.isNull():
            print(f"  ✅ Grid {i}: {pixmap.width()}x{pixmap.height()}")

print("\n✅ Canvas rendering complete!")
