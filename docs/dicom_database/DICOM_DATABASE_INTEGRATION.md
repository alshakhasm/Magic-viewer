# 🔗 Integration Guide: DICOMDatabase + LibraryPage

## Overview

This guide explains how to integrate the persistent **DICOMDatabase** with **LibraryPage** so that discovered DICOM series are automatically saved.

---

## Current State

### ✅ What's Working
- `SeriesDiscovery` - Finds DICOM series in folders
- `VolumeLoader` - Loads series into 3D volumes
- `DICOMDatabase` - Persists series locally
- `LibraryPage.browse_folder()` - Triggers auto-discovery

### ⏳ What's Needed
- Connect database to auto-discovery workflow
- Auto-save discovered series to database
- Display database series in UI
- Add search/browse interface for cached series

---

## Integration Points

### 1. Auto-Discovery Workflow

**Current flow:**
```
User clicks Browse
       ↓
browse_folder() runs
       ↓
SeriesDiscovery.scan_folder_for_series()
       ↓
Auto-load volumes
       ↓
Display in Volumes Panel
```

**Desired flow:**
```
User clicks Browse
       ↓
browse_folder() runs
       ↓
SeriesDiscovery.scan_folder_for_series()
       ↓
DICOMDatabase.add_series()  ← AUTO-SAVE
       ↓
Auto-load volumes
       ↓
Display in Volumes Panel
```

### 2. Code Changes Required

#### File: `magic_viewer/ui_library_page.py`

**Step 1: Import DICOMDatabase**

Add to imports:
```python
from magic_viewer.dicom_database import DICOMDatabase
```

**Step 2: Initialize database in LibraryPage.__init__()**

```python
def __init__(self):
    # ... existing code ...
    self.dicom_database = DICOMDatabase()  # Add this line
```

**Step 3: Modify auto_discover_series() method**

Find this method and update it:

```python
def auto_discover_series(self):
    """Auto-discover DICOM series and save to persistent database"""
    # ... existing discovery code ...
    
    # After discovering series, save to database
    for series_info in discovered_series:
        try:
            success, message = self.dicom_database.add_series(
                series_info, 
                series_info['dicom_files']
            )
            if success:
                self.log(f"✅ Saved to database: {series_info['series_description']}")
            else:
                self.log(f"⚠️ Database save failed: {message}")
        except Exception as e:
            self.log(f"❌ Error saving to database: {str(e)}")
    
    # ... existing loading code ...
```

**Step 4: Add new methods to browse database**

Add these methods to LibraryPage:

```python
def browse_database(self):
    """Browse series stored in persistent database"""
    try:
        # Get all series from database
        all_series = self.dicom_database.search_series()
        
        if not all_series:
            self.log("📭 No series in database yet")
            return
        
        # Display database series
        self.log(f"📊 Database contains {len(all_series)} series:")
        for series in all_series:
            self.log(
                f"  • {series['patient_name']} - "
                f"{series['series_description']} ({series['modality']})"
            )
    except Exception as e:
        self.log(f"❌ Error browsing database: {str(e)}")

def search_database_by_patient(self, patient_name):
    """Search database for series by patient name"""
    try:
        patients = self.dicom_database.search_patients(patient_name)
        
        if not patients:
            self.log(f"📭 No patient found: {patient_name}")
            return
        
        for patient in patients:
            self.log(f"👤 {patient['patient_name']} (ID: {patient['patient_id']})")
            
            # Get series for this patient
            series = self.dicom_database.search_series(patient_id=patient['patient_id'])
            self.log(f"   → {len(series)} series")
    except Exception as e:
        self.log(f"❌ Error searching database: {str(e)}")

def load_from_database(self, series_uid):
    """Load series from database"""
    try:
        files = self.dicom_database.get_series_files(series_uid)
        
        if not files:
            self.log(f"⚠️ No files found for series: {series_uid}")
            return
        
        # Load volume
        volume = VolumeLoader.load_dicom_series_from_files(files)
        
        self.log(f"✅ Loaded {len(files)} files from database")
        
        # Display volume (add to volumes panel)
        self._add_volume_to_panel(volume, series_uid)
    except Exception as e:
        self.log(f"❌ Error loading from database: {str(e)}")

def remove_from_database(self, series_uid):
    """Remove series from database"""
    try:
        success, message = self.dicom_database.remove_series(series_uid)
        
        if success:
            self.log(f"✅ {message}")
        else:
            self.log(f"❌ {message}")
    except Exception as e:
        self.log(f"❌ Error removing from database: {str(e)}")

def show_database_stats(self):
    """Display database statistics"""
    try:
        stats = self.dicom_database.get_database_stats()
        
        self.log("📊 Database Statistics:")
        self.log(f"  Location: {stats['database_path']}")
        self.log(f"  Patients: {stats['num_patients']}")
        self.log(f"  Studies: {stats['num_studies']}")
        self.log(f"  Series: {stats['num_series']}")
        self.log(f"  Files: {stats['total_files']}")
        self.log(f"  Size: {stats['folder_size_mb']:.2f} MB")
    except Exception as e:
        self.log(f"❌ Error getting stats: {str(e)}")
```

---

## Testing the Integration

### Test 1: Auto-save on discover

```python
# In LibraryPage or test file
page = LibraryPage()

# Browse a folder with DICOM files
page.browse_folder("/path/to/dicoms")

# Check database has series
stats = page.dicom_database.get_database_stats()
print(f"Series in database: {stats['num_series']}")  # Should be > 0
```

### Test 2: Search and load from database

```python
# Search for patient
patients = page.dicom_database.search_patients("John")

# Get their series
if patients:
    series = page.dicom_database.search_series(patient_id=patients[0]['patient_id'])
    
    # Load first series
    if series:
        files = page.dicom_database.get_series_files(series[0]['series_uid'])
        print(f"✅ Found {len(files)} files in database")
```

### Test 3: Database persistence

```python
# Close app (will persist database)
# Reopen app

# Data should still be there
stats = page.dicom_database.get_database_stats()
print(f"Series after restart: {stats['num_series']}")  # Should match previous
```

---

## UI Additions (Phase 2)

### Add Database Panel to LibraryPage

```python
# In LibraryPage UI setup

# Database search section
self.db_search_input = QLineEdit()
self.db_search_input.setPlaceholderText("Search by patient name...")
self.db_search_button = QPushButton("Search")
self.db_search_button.clicked.connect(lambda: self.search_database_by_patient(
    self.db_search_input.text()
))

# Database statistics button
self.db_stats_button = QPushButton("📊 Database Stats")
self.db_stats_button.clicked.connect(self.show_database_stats)

# Browse database button
self.db_browse_button = QPushButton("📂 Browse Cached Series")
self.db_browse_button.clicked.connect(self.browse_database)

# Create layout
db_layout = QHBoxLayout()
db_layout.addWidget(self.db_search_input)
db_layout.addWidget(self.db_search_button)
db_layout.addWidget(self.db_browse_button)
db_layout.addWidget(self.db_stats_button)

# Add to main layout
main_layout.addLayout(db_layout)
```

---

## File Organization

### Before Integration
```
Discovered series scattered
Series re-discovered each session
No persistent storage
```

### After Integration
```
~/.magic_viewer_dicom_database/
├── series/
│   └── organized by patient/study/series
├── metadata.db (indexed for fast search)
└── index.json (backup search index)

Benefits:
✓ Fast re-opening of recently used data
✓ Centralized storage
✓ Easy search and filtering
✓ Cross-session persistence
```

---

## Integration Checklist

- [ ] Add `DICOMDatabase` import to `ui_library_page.py`
- [ ] Initialize `self.dicom_database` in `LibraryPage.__init__()`
- [ ] Update `auto_discover_series()` to save to database
- [ ] Add `browse_database()` method
- [ ] Add `search_database_by_patient()` method
- [ ] Add `load_from_database()` method
- [ ] Add `remove_from_database()` method
- [ ] Add `show_database_stats()` method
- [ ] Test auto-save on folder browse
- [ ] Test search functionality
- [ ] Test persistence across app restart
- [ ] (Phase 2) Add UI buttons for database browsing
- [ ] (Phase 2) Add database search panel
- [ ] (Phase 2) Add statistics display

---

## Expected User Workflow

### Workflow 1: Discover and Auto-Save

```
1. User clicks "Browse" in Library Page
2. Selects folder with DICOM files
3. App discovers series
4. App auto-saves to database ✅
5. Volumes displayed
6. User sees: "✅ Saved to database: T2 FLAIR"
```

### Workflow 2: Re-open App and Browse Cache

```
1. User closes app
2. App closes (database persists)
3. User reopens app
4. User clicks "Browse Cached Series"
5. Sees all previously imported series
6. Clicks one to load
7. Volume loads instantly (no re-scanning)
```

### Workflow 3: Search by Patient

```
1. User enters patient name: "John"
2. Clicks "Search"
3. App shows all series for that patient
4. User selects series to view
5. Volume loads from database
```

---

## Performance Impact

### Operations
- **Auto-save**: +1 second per series (file copying)
- **Search**: <10ms (SQLite indexed query)
- **Load**: Same as before (file loading unchanged)

### Storage
- ~600 KB per 512×512 DICOM file
- ~100 KB SQLite database per 100 series
- Total: ~30-50 MB per 50-file series

---

## Summary

Integration steps:
1. ✅ Import DICOMDatabase
2. ✅ Initialize in __init__()
3. ✅ Modify auto_discover_series()
4. ✅ Add database methods
5. ✅ Test persistence and search
6. ⏳ (Phase 2) Add UI components

**After integration, users will have:**
- ✅ Automatic DICOM series caching
- ✅ Fast access to previously imported data
- ✅ Search by patient/modality
- ✅ Cross-session persistence
- ✅ Experience similar to 3D Slicer

**Status: Ready to implement!**
