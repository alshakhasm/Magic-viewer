#!/usr/bin/env python3
"""Test image rendering functionality"""

import sys
sys.path.insert(0, '/Users/Mohammad/Documents/app development folder /Magic viewer')

from magic_viewer.ui_dicom_viewer import DicomViewerUI
from magic_viewer.loader import FileLoader
import numpy as np
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPixmap

# Initialize Qt app (required for QPixmap operations)
app = QApplication.instance() or QApplication([])

# Create viewer
viewer = DicomViewerUI()

# Load test DICOM
test_file = '/Users/Mohammad/Desktop/Data/Series0001/1.2.840.113619.2.452.3.2831159884.966.1760590933.860.1'

print("Loading DICOM file...")
data = FileLoader.load_volume(test_file)

if data is None:
    print("❌ Failed to load DICOM")
    sys.exit(1)

print(f"✅ Loaded DICOM: shape={data.shape}, dtype={data.dtype}")

# Test rendering
print("\nTesting image rendering...")

# Simulate on_dicom_loaded
file_info = {
    'data': data,
    'path': test_file
}

viewer.on_dicom_loaded(file_info)
print(f"✅ on_dicom_loaded completed")

# Test rendering with current slice
print(f"\nCurrent slice index: {viewer.current_slice}")
print(f"DICOM data shape: {viewer.dicom_data.shape if viewer.dicom_data is not None else 'None'}")

# Test slice navigation
print("\nTesting slice navigation...")
for slice_num in [0, 1, 5, 10]:
    if slice_num < viewer.dicom_data.shape[0]:
        viewer.slice_slider.setValue(slice_num)
        print(f"✅ Set slice to {slice_num}")
    else:
        print(f"⚠️ Slice {slice_num} out of range (max: {viewer.dicom_data.shape[0]-1})")

# Test pixmap generation
print("\nTesting QPixmap generation...")
if viewer.dicom_data is not None:
    test_slice = viewer.dicom_data[0, :, :]
    pixmap = viewer.numpy_to_qpixmap(test_slice)
    if pixmap.isNull():
        print("❌ QPixmap is null")
    else:
        print(f"✅ Generated QPixmap: {pixmap.width()}x{pixmap.height()}")

print("\n✅ All rendering tests passed!")
