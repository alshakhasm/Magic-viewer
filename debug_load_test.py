#!/usr/bin/env python3
"""
Debug test: Load DICOM files and check table row counts
"""

import sys
from pathlib import Path
import time

sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from magic_viewer.volume_loader import VolumeLoader
from magic_viewer.ui_library_page import LibraryPage
import pydicom

# Find test DICOM files
pydicom_data = Path(__file__).parent / ".venv/lib/python3.11/site-packages/pydicom/data/test_files"
dcm_files = sorted([f for f in pydicom_data.glob("*.dcm") if f.stat().st_size > 1000])[:10]

print(f"Found {len(dcm_files)} DICOM files: {[f.name for f in dcm_files[:3]]}")

# Create app and library page
app = QApplication.instance() or QApplication(sys.argv)
lib_page = LibraryPage()

print("\n📍 STARTING TEST: Loading 3 series from same study")
print("─" * 70)

# Simulate loading 3 series (this will trigger refresh_tables multiple times)
for i, dcm_file in enumerate(dcm_files[:3]):
    print(f"\n🔄 Loading series {i+1}...")
    
    try:
        result = VolumeLoader.load_dicom_series_from_files([dcm_file])
        if result and result['volume'] is not None:
            volume_info = {
                'series_uid': f'test_series_{i}',
                'path': str(dcm_file.parent),
                'data': result['volume'],
                'series_info': result['series_info'],
                'type': 'volume_3d',
            }
            
            # Emit signal (this triggers add_volume in volumes_panel)
            lib_page.series_loaded.emit(volume_info)
            
            # Small delay to let signals process
            time.sleep(0.5)
            app.processEvents()
            
    except Exception as e:
        print(f"  Error: {e}")

print("\n" + "─" * 70)
print("✅ Test complete. Check debug output above for table row counts.")
print("   Should see: on_patient_selected() called 3 times, ending with 1 row per study")
