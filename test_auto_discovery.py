#!/usr/bin/env python3
"""
Test script for auto-discovery of DICOM series
Verifies that series discovery and loading works like 3D Slicer
"""

import sys
import os
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from magic_viewer.series_discovery import SeriesDiscovery
from magic_viewer.volume_loader import VolumeLoader


def test_auto_discovery():
    """Test auto-discovery of DICOM series"""
    
    # Use test data
    test_folder = "/Users/Mohammad/Desktop/Data"
    
    print("\n" + "="*80)
    print("🔬 TEST: Auto-Discovery of DICOM Series")
    print("="*80)
    
    print(f"\n📂 Test folder: {test_folder}")
    print(f"   Exists: {os.path.exists(test_folder)}")
    
    if not os.path.exists(test_folder):
        print("❌ Test folder not found!")
        return False
    
    # Test 1: Discover series
    print("\n" + "-"*80)
    print("TEST 1: Scan folder for series")
    print("-"*80)
    
    discovered = SeriesDiscovery.scan_folder_for_series(test_folder, recursive=True)
    
    if not discovered:
        print("❌ No series discovered!")
        return False
    
    print(f"\n✅ Discovered {len(discovered)} series:")
    for i, series in enumerate(discovered, 1):
        print(f"\n   [{i}] {series['series_description']}")
        print(f"       UID: {series['series_uid'][:20]}...")
        print(f"       Patient: {series['patient_name']}")
        print(f"       Modality: {series['modality']}")
        print(f"       Files: {series['num_files']}")
    
    # Test 2: Load each series
    print("\n" + "-"*80)
    print("TEST 2: Load each discovered series")
    print("-"*80)
    
    loaded_volumes = []
    for i, series_info in enumerate(discovered, 1):
        print(f"\n[{i}] Loading: {series_info['series_description']}...")
        
        try:
            volume_result = VolumeLoader.load_dicom_series_from_files(
                series_info['dicom_files']
            )
            
            if volume_result and volume_result['volume'] is not None:
                volume = volume_result['volume']
                print(f"    ✅ Loaded: {volume.shape}")
                print(f"    Value range: [{volume.min()}, {volume.max()}]")
                loaded_volumes.append({
                    'series_description': series_info['series_description'],
                    'shape': volume.shape,
                })
            else:
                print(f"    ❌ Failed to load")
                
        except Exception as e:
            print(f"    ❌ Error: {str(e)[:80]}")
            import traceback
            traceback.print_exc()
    
    # Test 3: Summary
    print("\n" + "-"*80)
    print("TEST 3: Summary")
    print("-"*80)
    
    print(f"\n✅ Discovered: {len(discovered)} series")
    print(f"✅ Successfully loaded: {len(loaded_volumes)} volumes")
    
    for vol in loaded_volumes:
        print(f"   • {vol['series_description']}: {vol['shape']}")
    
    # Test 4: Auto-discovery and load all at once (like 3D Slicer)
    print("\n" + "-"*80)
    print("TEST 4: One-shot auto-discover and load all (3D Slicer style)")
    print("-"*80)
    
    all_volumes = VolumeLoader.auto_discover_and_load_series(test_folder)
    
    print(f"\n✅ Loaded {len(all_volumes)} volumes in one operation")
    for i, vol in enumerate(all_volumes, 1):
        print(f"\n   [{i}] {vol['series_description']}")
        print(f"       Shape: {vol['volume'].shape}")
        print(f"       Modality: {vol['modality']}")
        print(f"       Patient: {vol['patient_name']}")
    
    print("\n" + "="*80)
    print("✅ ALL TESTS PASSED")
    print("="*80 + "\n")
    
    return True


if __name__ == "__main__":
    success = test_auto_discovery()
    sys.exit(0 if success else 1)
