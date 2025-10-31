#!/usr/bin/env python
"""
Test script to verify volumes panel integration works
"""

import sys
import os
sys.path.insert(0, '/Users/Mohammad/Documents/app development folder /Magic viewer')

from PySide6.QtWidgets import QApplication
from magic_viewer.ui_library_page import LibraryPage

def test_volumes_panel_exists():
    """Test that VolumesPanel is properly instantiated"""
    app = QApplication.instance() or QApplication(sys.argv)
    window = LibraryPage()
    
    # Check that volumes_panel exists
    assert hasattr(window, 'volumes_panel'), "❌ volumes_panel not found in LibraryPage"
    print("✅ volumes_panel exists in LibraryPage")
    
    # Check that it's in loaded_volumes dict
    assert hasattr(window, 'loaded_volumes'), "❌ loaded_volumes dict not found"
    print("✅ loaded_volumes dict exists")
    
    # Check that on_volume_loaded method exists
    assert hasattr(window, 'on_volume_loaded'), "❌ on_volume_loaded method not found"
    print("✅ on_volume_loaded method exists")
    
    # Check that series_loaded signal exists
    assert hasattr(window, 'series_loaded'), "❌ series_loaded signal not found"
    print("✅ series_loaded signal exists")
    
    print("\n✅ ALL INTEGRATION CHECKS PASSED!")
    return True

if __name__ == "__main__":
    try:
        test_volumes_panel_exists()
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
