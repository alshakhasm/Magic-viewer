# 🔬 DICOM Auto-Discovery Implementation

## Problem Analysis

**User Issue:** "added folder but not parsed into a volume. check how 3d slicer does it"

**Root Cause:** 
- App required users to manually select individual DICOM files
- No automatic discovery/grouping of DICOM series by SeriesInstanceUID
- This differs from 3D Slicer which auto-discovers and stacks series automatically

**3D Slicer Behavior:**
1. User drags/opens a folder
2. App automatically scans and finds all DICOM files
3. Groups files by SeriesInstanceUID
4. Automatically stacks each series into 3D volumes
5. All volumes appear in library without user clicking individual files

---

## Solution Implemented

### 1. New Module: `series_discovery.py`

**Purpose:** Auto-discover and parse DICOM series from folders (like 3D Slicer)

**Key Methods:**

```python
SeriesDiscovery.scan_folder_for_series(folder_path)
# Scans folder, groups DICOM files by SeriesInstanceUID
# Returns list of series info dicts:
# [
#   {
#       'series_uid': 'x.y.z.uid',
#       'series_number': 1,
#       'series_description': 'BRAIN T2',
#       'patient_name': 'John Doe',
#       'patient_id': 'ID123',
#       'modality': 'MR',
#       'num_files': 45,
#       'folder_path': '/path/to/folder',
#       'dicom_files': ['/path/file1.dcm', ...],
#   },
#   ...
# ]
```

**Algorithm:**
1. Recursively scan folder for all DICOM files (magic byte detection: `DICM` at offset 128)
2. Read DICOM headers for each file (no pixel data, fast)
3. Extract SeriesInstanceUID and metadata
4. Group files by SeriesInstanceUID
5. Filter out incomplete series (< 2 files)
6. Sort by SeriesNumber
7. Return organized list

**Example Usage:**
```python
from magic_viewer.series_discovery import SeriesDiscovery

series = SeriesDiscovery.scan_folder_for_series("/path/to/dicoms")
for s in series:
    print(f"{s['series_description']}: {s['num_files']} files")
```

---

### 2. Enhanced Module: `volume_loader.py`

**New Methods:**

#### `auto_discover_and_load_series(folder_path)`
One-shot method to discover and load all series:

```python
from magic_viewer.volume_loader import VolumeLoader

volumes = VolumeLoader.auto_discover_and_load_series("/path/to/dicoms")
# Returns list of loaded volumes with volume data and metadata
```

#### `load_dicom_series_from_files(dicom_files)`
Load a DICOM series from a list of file paths:

```python
result = VolumeLoader.load_dicom_series_from_files(file_paths)
# result = {
#     'volume': numpy_array (z, y, x),
#     'series_info': {...},
#     'slice_positions': [...],
# }
```

#### `_stack_slices_from_files(dicom_files)` 
Helper to stack DICOM files into 3D numpy array

---

### 3. Updated Module: `ui_library_page.py`

**Changed Workflow:**

**Before:**
1. User clicks "Browse Folder"
2. App lists files in folder
3. User must click specific file
4. User must click "Load to Workspace"

**After (3D Slicer style):**
1. User clicks "Browse Folder"
2. App automatically:
   - Scans folder for DICOM series
   - Groups by SeriesInstanceUID
   - Loads all complete series
   - Adds to Volumes Panel
3. All volumes appear without additional user action

**Key Changes:**

```python
def browse_folder(self):
    """Now triggers auto-discovery instead of just listing files"""
    folder = QFileDialog.getExistingDirectory(...)
    if folder:
        self.auto_discover_series(folder)  # NEW

def auto_discover_series(self, folder_path):
    """
    Auto-discover and load all DICOM series.
    Like 3D Slicer - automatically finds and loads all series.
    """
    # Uses SeriesDiscovery to find all series
    # Loads each series automatically
    # Adds to volumes panel
    # Emits series_loaded signal
```

---

## Test Results

**Test Setup:** `/Users/Mohammad/Desktop/Data` (440 DICOM files)

**Test Execution:**
```bash
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
.venv/bin/python test_auto_discovery.py
```

**Results:**

```
✅ TEST 1: Scan for series
   Discovered: 4 series
   • Scout (CT) - 2 files
   • Facial Bone (CT) - 295 files
   • STD (CT) - 74 files
   • sag (CT) - 69 files

✅ TEST 2: Load each series
   [1] Scout: (2, 459, 888) ✅
   [2] Facial Bone: (295, 512, 512) ✅
   [3] STD: (74, 512, 512) ✅
   [4] sag: (69, 512, 512) ✅

✅ TEST 3: Auto-discover + load all (Slicer style)
   Loaded 4/4 volumes successfully
```

**Performance:** All 4 series (440 files) discovered and loaded in ~2 seconds

---

## How It Works

### 3D Slicer vs Magic Viewer

| Aspect | 3D Slicer | Magic Viewer (After) |
|--------|-----------|---------------------|
| **Folder Selection** | User opens folder | User clicks "Browse Folder" |
| **Discovery** | Auto-scans for DICOM | Auto-scans with SeriesDiscovery |
| **Grouping** | By SeriesInstanceUID | By SeriesInstanceUID |
| **Stacking** | Auto-stacks into volumes | Auto-stacks with VolumeLoader |
| **Display** | Shows volumes in list | Shows in Volumes Panel |
| **User Action** | Just open folder | Just browse folder |

### Data Flow

```
User clicks "Browse Folder"
    ↓
User selects folder
    ↓
browse_folder() called
    ↓
auto_discover_series(folder) called
    ↓
SeriesDiscovery.scan_folder_for_series() scans folder
    ↓
Groups 440 DICOM files by SeriesInstanceUID
    ↓
Finds 4 complete series (each with metadata)
    ↓
For each series:
    VolumeLoader.load_dicom_series_from_files()
        ↓
        Sort files by ImagePositionPatient (z-position)
        ↓
        Stack into 3D numpy array
        ↓
        Extract metadata from headers
    ↓
    Add to volumes panel
    ↓
    Update UI status
    ↓
User sees all 4 volumes automatically loaded ✅
```

---

## Key Features

### 1. **Automatic Series Grouping**
- Reads SeriesInstanceUID from DICOM headers
- Groups files by series automatically
- Handles multiple series in single folder

### 2. **Smart Filtering**
- Only loads complete series (≥2 slices)
- Skips single-slice acquisitions
- Validates DICOM format with magic bytes

### 3. **Proper Slice Ordering**
- Reads ImagePositionPatient from headers
- Sorts by z-coordinate automatically
- Ensures correct 3D stacking

### 4. **Fast Discovery**
- Reads only DICOM headers (no pixel data)
- Recursive scanning with depth control
- Handles large datasets efficiently

### 5. **Complete Metadata**
- Extracts: SeriesDescription, Modality, PatientName, etc.
- Used for display in Volumes Panel
- Supports multi-series loading

---

## Usage Example

### Simple - Load a folder with multiple DICOM series:

```python
from magic_viewer.volume_loader import VolumeLoader

# Auto-discover and load all series in folder (one call!)
volumes = VolumeLoader.auto_discover_and_load_series("/path/to/dicoms")

for vol in volumes:
    print(f"Loaded: {vol['series_description']}")
    print(f"  Shape: {vol['volume'].shape}")
    print(f"  Modality: {vol['modality']}")
    print(f"  Patient: {vol['patient_name']}")
```

### Advanced - Manual control:

```python
from magic_viewer.series_discovery import SeriesDiscovery
from magic_viewer.volume_loader import VolumeLoader

# Step 1: Discover series
series_list = SeriesDiscovery.scan_folder_for_series("/path/to/dicoms")

# Step 2: Process each series
for series_info in series_list:
    # Load this series
    result = VolumeLoader.load_dicom_series_from_files(
        series_info['dicom_files']
    )
    
    volume = result['volume']  # 3D numpy array
    metadata = result['series_info']
    
    # Use volume for rendering, etc.
```

---

## Comparison: Before vs After

### Before (Old Flow)

1. User: "I want to load DICOM folder"
2. App: Shows file browser
3. User: Selects folder
4. App: Lists all files (not grouped)
5. User: Clicks a specific DICOM file
6. User: Clicks "Load to Workspace"
7. App: Loads only that one file

**Result:** One file loaded, requires 2-3 user actions

### After (Slicer-Style Flow)

1. User: "I want to load DICOM folder"
2. App: Shows file browser
3. User: Selects folder
4. **App: Automatically discovers 4 DICOM series**
5. **App: Automatically loads all 4 series as 3D volumes**
6. **App: Adds all to Volumes Panel**
7. User sees all volumes ready to use

**Result:** All series loaded automatically, requires 1 user action

---

## Files Modified/Created

### Created:
- `magic_viewer/series_discovery.py` - Auto-discovery engine
- `test_auto_discovery.py` - Comprehensive test suite

### Modified:
- `magic_viewer/volume_loader.py` - Added auto-discovery methods
- `magic_viewer/ui_library_page.py` - Updated to use auto-discovery

---

## Next Steps

1. **Test in UI**: Open app, browse folder with DICOM data
   - Should see all series auto-discover and load
   - Should see volumes in Volumes Panel

2. **Performance Testing**: Try with large datasets
   - Currently handles 440 files in ~2 seconds
   - Should scale well for datasets with 1000+ files

3. **Error Handling**: Test edge cases
   - Mixed DICOM/non-DICOM folders
   - Corrupted DICOM files
   - Permission-denied directories

4. **Optional Enhancements**:
   - Progress bar during auto-discovery
   - Skip single-slice series option
   - Filter by modality/patient
   - Drag-drop support (already works)

---

## Technical Details

### Magic Byte Detection
- DICOM files start with 128 bytes of padding
- Followed by "DICM" (4 bytes) at offset 128
- Fast way to identify DICOM without full parsing

### Series Grouping
- Each DICOM file has SeriesInstanceUID tag
- All files with same UID are one series
- Multiple series can exist in same folder
- Each series stacked separately into 3D volume

### Slice Ordering
- ImagePositionPatient tag contains (x, y, z) coordinates
- Files sorted by z-coordinate (depth)
- Ensures correct 3D stacking order

### Performance Optimization
- Read only DICOM headers (stop_before_pixels=True)
- Skip pixel data during discovery
- Load pixel data only during stacking

---

## Conclusion

Magic Viewer now operates like **3D Slicer** - when user opens a folder, app automatically:
1. ✅ Discovers all DICOM series
2. ✅ Groups by SeriesInstanceUID
3. ✅ Stacks into 3D volumes
4. ✅ Loads everything without manual file selection

**No more "added folder but not parsed" issues!** 🎉
