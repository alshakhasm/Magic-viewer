#!/usr/bin/env python3
"""
Test script to verify metadata display in library page
"""

import sys
from pathlib import Path

# Add magic_viewer to path
sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from magic_viewer.ui_library_page import LibraryPage
from magic_viewer.volume_loader import VolumeLoader
import pydicom
from pathlib import Path

def test_metadata_display():
    """Test metadata display with sample DICOM"""
    app = QApplication(sys.argv)
    
    # Create library page
    lib_page = LibraryPage()
    lib_page.show()
    lib_page.resize(1400, 900)
    
    # Find sample DICOM files
    pydicom_data = Path(__file__).parent / ".venv/lib/python3.11/site-packages/pydicom/data/test_files"
    
    # List available test files
    dcm_files = list(pydicom_data.glob("*.dcm"))
    
    if dcm_files:
        print(f"✅ Found {len(dcm_files)} DICOM test files")
        
        # Try to load first few files as a series
        test_files = sorted(dcm_files)[:10]  # Take first 10
        
        print(f"\n📂 Attempting to load {len(test_files)} test files...")
        
        try:
            result = VolumeLoader.load_dicom_series_from_files(test_files)
            if result and result['volume'] is not None:
                print(f"✅ Volume loaded successfully: {result['volume'].shape}")
                
                # Create volume info dict
                volume_info = {
                    'series_uid': 'test_series_001',
                    'path': str(pydicom_data),
                    'data': result['volume'],
                    'series_info': result['series_info'],
                    'type': 'volume_3d',
                }
                
                # Emit the loaded volume to trigger metadata display
                lib_page.series_loaded.emit(volume_info)
                
                print("\n✅ Volume loaded signal emitted")
                print("\n📋 Checking metadata display...")
                
                # Check if metadata was captured
                if lib_page.current_metadata:
                    print("\n✅ Metadata captured successfully!")
                    print("\nMetadata fields:")
                    for key, value in lib_page.current_metadata.items():
                        print(f"  {key}: {str(value)[:60]}")
                else:
                    print("⚠️  Metadata dict is empty")
                
                # Check if metadata text was updated
                metadata_text = lib_page.metadata_text.toPlainText()
                if metadata_text and len(metadata_text) > 10:
                    print(f"\n✅ Metadata display updated ({len(metadata_text)} chars)")
                    print("\n📊 Metadata Display Preview:")
                    print(metadata_text[:500])
                else:
                    print("⚠️  Metadata text not updated")
            else:
                print("❌ Failed to load volume")
        except Exception as e:
            print(f"❌ Error loading volume: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("⚠️  No DICOM test files found")
    
    sys.exit(0)

if __name__ == "__main__":
    test_metadata_display()
