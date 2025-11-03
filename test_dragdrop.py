#!/usr/bin/env python3
"""Test drag-drop import by simulating folder drop"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from magic_viewer.ui_library_page import LibraryPage

# Find test DICOM folder
pydicom_data = Path(__file__).parent / ".venv/lib/python3.11/site-packages/pydicom/data/test_files"

if not pydicom_data.exists():
    print(f"❌ Test folder not found: {pydicom_data}")
    sys.exit(1)

print("=" * 70)
print("DRAG-DROP TEST: Simulating folder drop")
print("=" * 70)
print(f"\n📂 Test folder: {pydicom_data}")

# Create app
app = QApplication.instance() or QApplication(sys.argv)
lib_page = LibraryPage()

print("\n🔄 Calling auto_discover_series()...")
try:
    lib_page.auto_discover_series(str(pydicom_data))
    print("\n✅ auto_discover_series() completed successfully")
except Exception as e:
    print(f"\n❌ Error in auto_discover_series(): {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Check if volumes were loaded
volumes_count = lib_page.volumes_panel.studies_table.rowCount()
print(f"\n📊 Studies table now shows: {volumes_count} row(s)")

if volumes_count > 0:
    print("✅ SUCCESS: Drag-drop import is working!")
    sys.exit(0)
else:
    print("❌ FAILED: No volumes loaded")
    sys.exit(1)
