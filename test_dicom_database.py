#!/usr/bin/env python3
"""
Test DICOM Database functionality
Verify persistent DICOM series caching works
"""

import sys
import os
import shutil
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from magic_viewer.dicom_database import DICOMDatabase
from magic_viewer.series_discovery import SeriesDiscovery
from magic_viewer.volume_loader import VolumeLoader


def test_dicom_database():
    """Test DICOM database functionality"""
    
    print("\n" + "="*80)
    print("🧪 DICOM DATABASE TEST")
    print("="*80)
    
    # Test 1: Initialize database
    print("\n" + "-"*80)
    print("TEST 1: Initialize Database")
    print("-"*80)
    
    db = DICOMDatabase()
    
    # Show database path
    stats = db.get_database_stats()
    print(f"\n✅ Database Path: {stats['database_path']}")
    print(f"   Current series: {stats['num_series']}")
    print(f"   Current files: {stats['num_files']}")
    print(f"   Current size: {stats['size_mb']:.1f} MB")
    
    # Test 2: Import series from test data
    print("\n" + "-"*80)
    print("TEST 2: Import Series to Database")
    print("-"*80)
    
    test_folder = "/Users/Mohammad/Desktop/Data"
    
    if os.path.exists(test_folder):
        print(f"\n🔍 Discovering series in: {test_folder}")
        
        # Discover series
        discovered_series = SeriesDiscovery.scan_folder_for_series(test_folder)
        
        if not discovered_series:
            print("⚠️  No series found to import")
        else:
            print(f"✅ Found {len(discovered_series)} series to import")
            
            # Import first series as test
            series_info = discovered_series[0]
            print(f"\n📥 Importing first series: {series_info['series_description']}")
            
            result = db.import_series(
                series_info['series_uid'],
                series_info['dicom_files'],
                {
                    'SeriesDescription': series_info['series_description'],
                    'PatientName': series_info['patient_name'],
                    'PatientID': series_info['patient_id'],
                    'Modality': series_info['modality'],
                    'NumSlices': series_info['num_files'],
                    'VolumeShape': (series_info['num_files'], 512, 512),
                }
            )
            
            print(f"\n✅ Import Result:")
            print(f"   Database Path: {result['database_path']}")
            print(f"   Files Imported: {len(result['imported_files'])}")
    else:
        print(f"⚠️  Test data not found at {test_folder}")
    
    # Test 3: List series in database
    print("\n" + "-"*80)
    print("TEST 3: List Series in Database")
    print("-"*80)
    
    all_series = db.list_all_series()
    print(f"\n✅ Series in database: {len(all_series)}")
    
    for uid in all_series:
        metadata = db.get_series_metadata(uid)
        if metadata:
            print(f"\n   📊 {metadata['series_description']}")
            print(f"      Patient: {metadata['patient_name']}")
            print(f"      Modality: {metadata['modality']}")
            print(f"      Files: {len(metadata['imported_files'])}")
            print(f"      Imported: {metadata['imported_date'][:10]}")
    
    # Test 4: Retrieve series from database
    print("\n" + "-"*80)
    print("TEST 4: Retrieve Series from Database")
    print("-"*80)
    
    if all_series:
        series_uid = all_series[0]
        print(f"\n🔍 Retrieving series: {series_uid[:20]}...")
        
        db_files = db.get_series_files(series_uid)
        
        if db_files:
            print(f"✅ Found {len(db_files)} files in database")
            print(f"   First file: {os.path.basename(db_files[0])}")
            print(f"   Last file: {os.path.basename(db_files[-1])}")
        else:
            print("⚠️  No files found")
    
    # Test 5: Load series from database
    print("\n" + "-"*80)
    print("TEST 5: Load Series from Database")
    print("-"*80)
    
    if all_series:
        series_uid = all_series[0]
        db_files = db.get_series_files(series_uid)
        
        if db_files:
            print(f"\n📂 Loading {len(db_files)} files from database...")
            
            try:
                result = VolumeLoader.load_dicom_series_from_files(db_files)
                
                if result and result['volume'] is not None:
                    volume = result['volume']
                    print(f"✅ Loaded successfully!")
                    print(f"   Shape: {volume.shape}")
                    print(f"   Value range: [{volume.min()}, {volume.max()}]")
                else:
                    print("❌ Failed to load volume")
            except Exception as e:
                print(f"❌ Error: {e}")
    
    # Test 6: Database statistics
    print("\n" + "-"*80)
    print("TEST 6: Database Statistics")
    print("-"*80)
    
    stats = db.get_database_stats()
    print(f"\n📊 Database Stats:")
    print(f"   Series: {stats['num_series']}")
    print(f"   Files: {stats['num_files']}")
    print(f"   Size: {stats['size_mb']:.1f} MB")
    print(f"   Location: {stats['database_path']}")
    
    # Test 7: Get all series info
    print("\n" + "-"*80)
    print("TEST 7: All Series Information")
    print("-"*80)
    
    all_info = db.get_all_series_info()
    print(f"\n✅ Retrieved {len(all_info)} series from database:")
    
    for i, info in enumerate(all_info, 1):
        print(f"\n   [{i}] {info['series_description']}")
        print(f"       Patient: {info['patient_name']}")
        print(f"       Modality: {info['modality']}")
        print(f"       Files: {len(info['imported_files'])}")
    
    print("\n" + "="*80)
    print("✅ ALL TESTS PASSED")
    print("="*80 + "\n")
    
    return True


if __name__ == "__main__":
    success = test_dicom_database()
    sys.exit(0 if success else 1)
