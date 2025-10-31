#!/usr/bin/env python3
"""
Comprehensive test for metadata display in library
Tests the full workflow: load → extract → display
"""

import sys
from pathlib import Path

# Add to path
sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from magic_viewer.volume_loader import VolumeLoader
from magic_viewer.ui_library_page import LibraryPage
import pydicom

def test_metadata_complete():
    """Test complete metadata flow"""
    
    print("=" * 70)
    print("METADATA DISPLAY - COMPREHENSIVE TEST")
    print("=" * 70)
    
    # 1. Find test DICOM files
    print("\n1️⃣  FINDING TEST DICOM FILES")
    print("─" * 70)
    
    pydicom_data = Path(__file__).parent / ".venv/lib/python3.11/site-packages/pydicom/data/test_files"
    dcm_files = sorted([f for f in pydicom_data.glob("*.dcm") if f.stat().st_size > 1000])[:10]
    
    if not dcm_files:
        print("❌ No DICOM test files found")
        return False
    
    print(f"✅ Found {len(dcm_files)} test DICOM files")
    for f in dcm_files[:3]:
        print(f"  - {f.name}")
    
    # 2. Load volume with VolumeLoader
    print("\n2️⃣  LOADING VOLUME")
    print("─" * 70)
    
    try:
        result = VolumeLoader.load_dicom_series_from_files(dcm_files)
        if not result or result['volume'] is None:
            print("❌ Failed to load volume")
            return False
        
        volume_shape = result['volume'].shape
        print(f"✅ Volume loaded: {volume_shape}")
        
        series_info = result['series_info']
        print(f"✅ Metadata extracted from DICOM headers")
        
    except Exception as e:
        print(f"❌ Error loading volume: {e}")
        return False
    
    # 3. Create LibraryPage and prepare volume info
    print("\n3️⃣  PREPARING LIBRARY PAGE")
    print("─" * 70)
    
    try:
        lib_page = LibraryPage()
        print("✅ Library page created")
        
        volume_info = {
            'series_uid': 'test_001',
            'path': str(pydicom_data),
            'data': result['volume'],
            'series_info': series_info,
            'type': 'volume_3d',
        }
        print("✅ Volume info dict prepared")
        
    except Exception as e:
        print(f"❌ Error creating library page: {e}")
        return False
    
    # 4. Emit volume loaded signal
    print("\n4️⃣  EMITTING VOLUME LOADED SIGNAL")
    print("─" * 70)
    
    try:
        lib_page.series_loaded.emit(volume_info)
        print("✅ Volume loaded signal emitted")
        
    except Exception as e:
        print(f"❌ Error emitting signal: {e}")
        return False
    
    # 5. Verify metadata was captured
    print("\n5️⃣  VERIFYING METADATA CAPTURE")
    print("─" * 70)
    
    if not lib_page.current_metadata:
        print("❌ Metadata dict is empty")
        return False
    
    print(f"✅ Metadata captured ({len(lib_page.current_metadata)} fields):")
    required_fields = [
        'PatientName', 'PatientID', 'Modality', 'SeriesDescription',
        'SeriesNumber', 'NumSlices', 'VolumeShape'
    ]
    
    for field in required_fields:
        value = lib_page.current_metadata.get(field, 'MISSING')
        status = "✓" if field in lib_page.current_metadata else "✗"
        print(f"  {status} {field}: {str(value)[:50]}")
    
    # 6. Verify metadata display was updated
    print("\n6️⃣  VERIFYING METADATA DISPLAY")
    print("─" * 70)
    
    metadata_text = lib_page.metadata_text.toPlainText()
    
    if not metadata_text or len(metadata_text) < 100:
        print("❌ Metadata text not properly formatted")
        return False
    
    print(f"✅ Metadata display updated ({len(metadata_text)} characters)")
    
    # Check for expected sections
    sections_expected = [
        '📋 PATIENT INFORMATION',
        '📊 SERIES INFORMATION',
        '🔷 VOLUME INFORMATION',
        '📅 ADDITIONAL'
    ]
    
    print("\nDisplay sections found:")
    for section in sections_expected:
        if section in metadata_text:
            print(f"  ✓ {section}")
        else:
            print(f"  ✗ {section} (MISSING)")
    
    # 7. Display preview of formatted metadata
    print("\n7️⃣  METADATA DISPLAY PREVIEW")
    print("─" * 70)
    
    preview_lines = metadata_text.split('\n')[:20]
    for line in preview_lines:
        print(line)
    
    # 8. Final verification
    print("\n8️⃣  FINAL VERIFICATION")
    print("─" * 70)
    
    all_fields_present = all(field in lib_page.current_metadata for field in required_fields)
    display_formatted = len(metadata_text) > 100 and '═' in metadata_text
    
    if all_fields_present and display_formatted:
        print("✅ All required fields present and formatted")
    else:
        print("⚠️  Some checks failed")
        return False
    
    print("\n" + "=" * 70)
    print("✅ METADATA DISPLAY TEST COMPLETE - ALL SYSTEMS GO!")
    print("=" * 70)
    
    return True

if __name__ == "__main__":
    # Create QApplication FIRST
    app = QApplication.instance() or QApplication(sys.argv)
    
    success = test_metadata_complete()
    sys.exit(0 if success else 1)
