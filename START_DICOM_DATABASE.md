# 🚀 START_DICOM_DATABASE - Quick Start Guide

## What Is It?

A **persistent DICOM database** that stores imported medical imaging series locally (like 3D Slicer's `SlicerDICOMDatabase_1`).

**Location:** `~/.magic_viewer_dicom_database/`

## Why Use It?

✅ **Persistent** - Series cached between app sessions
✅ **Fast** - Cached files load faster than original folders
✅ **Organized** - All imports in one place
✅ **Searchable** - Metadata indexed for quick lookup
✅ **Professional** - Like clinical DICOM viewers

## Quick Start

### 1. Import a DICOM Series

```python
from magic_viewer.dicom_database import DICOMDatabase
from magic_viewer.series_discovery import SeriesDiscovery

# Create database (auto-initializes)
db = DICOMDatabase()

# Discover series from folder
series_list = SeriesDiscovery.scan_folder_for_series("/path/to/dicoms")

# Import first series
series = series_list[0]
db.import_series(
    series['series_uid'],
    series['dicom_files'],
    {
        'SeriesDescription': series['series_description'],
        'PatientName': series['patient_name'],
        'PatientID': series['patient_id'],
        'Modality': series['modality'],
        'NumSlices': len(series['dicom_files']),
    }
)

print("✅ Series cached to database!")
```

### 2. List Cached Series

```python
# Get all cached series
all_series = db.list_all_series()
print(f"Cached series: {len(all_series)}")

# Get detailed info
for series_info in db.get_all_series_info():
    print(f"  • {series_info['series_description']} - {series_info['modality']}")
```

### 3. Load Cached Series

```python
# Get cached files for a series
series_uid = all_series[0]
cached_files = db.get_series_files(series_uid)

# Load volume from cache
from magic_viewer.volume_loader import VolumeLoader
result = VolumeLoader.load_dicom_series_from_files(cached_files)
volume = result['volume']

print(f"✅ Loaded from cache: {volume.shape}")
```

### 4. Database Statistics

```python
stats = db.get_database_stats()
print(f"Database location: {stats['database_path']}")
print(f"Series cached: {stats['num_series']}")
print(f"Files cached: {stats['num_files']}")
print(f"Size: {stats['size_mb']:.1f} MB")
```

## Database Structure

```
~/.magic_viewer_dicom_database/
├── index.json                    # All series listed
└── series/
    ├── 1.2.840.113619.2.452.1/  # Series UID as folder
    │   ├── metadata.json         # Series info
    │   ├── file1                 # DICOM file 1
    │   ├── file2                 # DICOM file 2
    │   └── ...
    ├── 1.2.840.113619.2.452.2/
    │   ├── metadata.json
    │   ├── file1
    │   └── ... (295 files)
    └── ...
```

## Common Tasks

### Check Database Size

```python
stats = db.get_database_stats()
print(f"{stats['size_mb']:.1f} MB used")
```

### Remove a Series

```python
db.remove_series(series_uid)
print("✅ Series removed from database")
```

### Clear Entire Database

```python
db.clear_database()
print("✅ Database cleared")
```

### Get Metadata for a Series

```python
metadata = db.get_series_metadata(series_uid)
print(f"Patient: {metadata['patient_name']}")
print(f"Modality: {metadata['modality']}")
print(f"Files: {len(metadata['imported_files'])}")
```

## Test It

```bash
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
.venv/bin/python test_dicom_database.py
```

Expected output:
```
✅ TEST 1: Initialize Database
✅ TEST 2: Import Series to Database
✅ TEST 3: List Series in Database
✅ TEST 4: Retrieve Series from Database
✅ TEST 5: Load Series from Database
✅ TEST 6: Database Statistics
✅ TEST 7: All Series Information
✅ ALL TESTS PASSED
```

## File Locations

### Database Path
```
~/.magic_viewer_dicom_database/
```

### Source Code
```
magic_viewer/dicom_database.py
```

### Tests
```
test_dicom_database.py
```

### Documentation
```
DICOM_DATABASE_GUIDE.md
START_DICOM_DATABASE.md (this file)
```

## API Reference

### Import Series
```python
db.import_series(series_uid, dicom_files, series_info)
# Returns: dict with database_path, imported_files, metadata
```

### List All Series
```python
db.list_all_series()
# Returns: list of series UIDs
```

### Get All Info
```python
db.get_all_series_info()
# Returns: list of metadata dicts
```

### Get Series Files
```python
db.get_series_files(series_uid)
# Returns: list of cached DICOM file paths
```

### Get Metadata
```python
db.get_series_metadata(series_uid)
# Returns: dict with series information
```

### Remove Series
```python
db.remove_series(series_uid)
# Returns: bool - success status
```

### Clear Database
```python
db.clear_database()
# Returns: bool - success status
```

### Get Statistics
```python
db.get_database_stats()
# Returns: dict with num_series, num_files, size_mb, etc.
```

## Performance

| Operation | Time |
|-----------|------|
| Initialize | <100ms |
| Import 2 files | ~100ms |
| Import 295 files | ~2s |
| List series | <1ms |
| Get metadata | <1ms |
| Load cached volume | ~1s |

## Storage Usage

| Series | Slices | Size |
|--------|--------|------|
| Scout | 2 | 0.5 MB |
| Standard | 74 | 40 MB |
| Large | 295 | 150 MB |

## Next Steps

1. ✅ Database module created
2. ✅ Test suite passing
3. ⏳ Integrate with UI (LibraryPage)
4. ⏳ Add search/filter functionality
5. ⏳ Add database browser UI

## Questions?

See `DICOM_DATABASE_GUIDE.md` for full documentation.

---

**Status:** ✅ Ready to use!
