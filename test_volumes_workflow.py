#!/usr/bin/env python
"""
Test end-to-end volumes panel workflow
"""

import sys
import os
sys.path.insert(0, '/Users/Mohammad/Documents/app development folder /Magic viewer')

from PySide6.QtWidgets import QApplication
from magic_viewer.ui_library_page import LibraryPage
from magic_viewer.volume_loader import VolumeLoader

def test_end_to_end():
    """Test the complete workflow: browse → load → display in panel"""
    app = QApplication.instance() or QApplication(sys.argv)
    window = LibraryPage()
    
    print("=" * 60)
    print("TESTING VOLUMES PANEL END-TO-END WORKFLOW")
    print("=" * 60)
    
    # Step 1: Add folder to library
    test_folder = "/Users/Mohammad/Desktop/Data"
    if os.path.exists(test_folder):
        print(f"\n✅ Test folder exists: {test_folder}")
        window.library.root_path = test_folder
        window.refresh_library()
        print(f"✅ Found {len(window.library.scan_directory())} files in library")
    else:
        print(f"❌ Test folder not found: {test_folder}")
        return False
    
    # Step 2: Load a DICOM series
    print("\n📂 Loading first DICOM series...")
    files = window.library.scan_directory()
    if files:
        first_file = files[0]['path']
        series_folder = os.path.dirname(first_file)
        print(f"   File: {first_file}")
        print(f"   Series folder: {series_folder}")
        
        # Load the series
        try:
            result = VolumeLoader.load_dicom_series(series_folder)
            if result and result['volume'] is not None:
                print(f"✅ Series loaded successfully!")
                print(f"   Shape: {result['volume'].shape}")
                print(f"   Modality: {result['series_info']['Modality']}")
                print(f"   Patient: {result['series_info']['PatientName']}")
                print(f"   Slices: {result['series_info']['NumSlices']}")
                
                # Step 3: Simulate loading via signal (this triggers on_volume_loaded)
                print("\n📡 Emitting series_loaded signal...")
                window.series_loaded.emit(result)
                
                # Step 4: Check that volume was added to panel
                print("\n📊 Checking volumes panel...")
                panel = window.volumes_panel
                
                # Check series table has rows (new table-based interface)
                series_row_count = panel.series_table.rowCount()
                print(f"   Volumes panel series rows: {series_row_count}")
                
                if series_row_count > 0:
                    print("✅ Volume successfully added to volumes panel!")
                    # Check patients tab
                    patients_row_count = panel.patients_table.rowCount()
                    print(f"   Patients tab rows: {patients_row_count}")
                    # Check studies tab
                    studies_row_count = panel.studies_table.rowCount()
                    print(f"   Studies tab rows: {studies_row_count}")
                    print("\n" + "=" * 60)
                    print("✅ END-TO-END TEST PASSED!")
                    print("=" * 60)
                    return True
                else:
                    print("⚠️  Volume not visible in panel series table")
                    return False
            else:
                print(f"❌ Failed to load series")
                return False
        except Exception as e:
            print(f"❌ Error loading series: {e}")
            import traceback
            traceback.print_exc()
            return False
    else:
        print("❌ No files found in library")
        return False

if __name__ == "__main__":
    try:
        success = test_end_to_end()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
