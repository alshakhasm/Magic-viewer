#!/usr/bin/env python3
"""
Final verification: Load 3 series from same study and verify ONE row in studies table
"""

import sys
from pathlib import Path
import time

sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from magic_viewer.volume_loader import VolumeLoader
from magic_viewer.ui_library_page import LibraryPage

# Find test DICOM files
pydicom_data = Path(__file__).parent / ".venv/lib/python3.11/site-packages/pydicom/data/test_files"
dcm_files = sorted([f for f in pydicom_data.glob("*.dcm") if f.stat().st_size > 1000])[:10]

print("=" * 70)
print("FINAL VERIFICATION: ONE ROW PER STUDY (No Duplicates)")
print("=" * 70)

if not dcm_files:
    print("❌ No DICOM files found")
    sys.exit(1)

# Create app and library page
app = QApplication.instance() or QApplication(sys.argv)
lib_page = LibraryPage()

print(f"\n📂 Found {len(dcm_files)} test DICOM files")
print(f"🔄 Loading first 3 series (simulating 3 series from same study)...\n")

# Load 3 series to trigger refresh_tables 3 times
for i, dcm_file in enumerate(dcm_files[:3]):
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
            
            lib_page.series_loaded.emit(volume_info)
            time.sleep(0.3)
            app.processEvents()
            
            # Get current row count from volumes panel
            row_count = lib_page.volumes_panel.studies_table.rowCount()
            print(f"  Series {i+1}: {row_count} row(s) in Studies table")
            
    except Exception as e:
        print(f"  Series {i+1}: Error - {e}")

print("\n" + "=" * 70)
final_rows = lib_page.volumes_panel.studies_table.rowCount()

if final_rows == 1:
    print(f"✅ SUCCESS: Studies table has {final_rows} row (ONE study)")
    print("   No duplicates detected!")
    sys.exit(0)
else:
    print(f"❌ FAILED: Studies table has {final_rows} rows (expected 1)")
    print("   Problem still exists!")
    sys.exit(1)
