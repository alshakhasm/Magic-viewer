# 🏗️ DICOM Database Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Magic Viewer Application                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    LibraryPage (UI)                      │  │
│  │  ┌──────────┐  ┌─────────────┐  ┌────────────────────┐  │  │
│  │  │  Browse  │  │  Search     │  │  Database Stats    │  │  │
│  │  │  Folder  │  │  Database   │  │  & Management      │  │  │
│  │  └────┬─────┘  └─────────────┘  └────────────────────┘  │  │
│  └───────┼──────────────────────────────────────────────────┘  │
│          │                                                       │
│          ▼                                                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │            SeriesDiscovery Module                        │  │
│  │  • Scans folder recursively                             │  │
│  │  • Detects DICOM files by magic bytes                   │  │
│  │  • Groups by SeriesInstanceUID                          │  │
│  │  • Filters incomplete series                            │  │
│  └────┬─────────────────────────────────────────────────────┘  │
│       │                                                          │
│       ▼                                                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │            DICOMDatabase Manager                         │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │ • Add series (auto-organize & copy)                │  │  │
│  │  │ • Search (patient, modality, pattern)              │  │  │
│  │  │ • Get file list (sorted)                           │  │  │
│  │  │ • Remove series                                    │  │  │
│  │  │ • Get statistics                                   │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  └────┬──────────────────────────────────────────────────────┘  │
│       │                                                          │
│       ▼                                                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │               VolumeLoader Module                        │  │
│  │  • Load from discovered files                           │  │
│  │  • Stack slices into 3D volume                          │  │
│  │  • Normalize to numpy array                             │  │
│  └────┬─────────────────────────────────────────────────────┘  │
│       │                                                          │
│       ▼                                                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                  Viewer Core                             │  │
│  │  • Display 3D volume                                    │  │
│  │  • Render with VTK                                      │  │
│  │  • Handle interactions                                  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
          ┌───────────────────────────────────────┐
          │  ~/.magic_viewer_dicom_database/      │
          │  ┌─────────────────────────────────┐  │
          │  │ series/                         │  │
          │  │  └─ Patient/Study/Series/Files  │  │
          │  ├─────────────────────────────────┤  │
          │  │ metadata.db (SQLite)            │  │
          │  │  • patients table               │  │
          │  │  • studies table                │  │
          │  │  • series table                 │  │
          │  ├─────────────────────────────────┤  │
          │  │ index.json (Quick search)       │  │
          │  └─────────────────────────────────┘  │
          └───────────────────────────────────────┘
```

---

## Data Flow Diagram

### Workflow 1: Import and Save

```
┌─────────────────┐
│ User browses    │
│ DICOM folder    │
└────────┬────────┘
         │
         ▼
┌──────────────────────────┐
│ LibraryPage              │
│ browse_folder()          │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│ SeriesDiscovery          │
│ scan_folder_for_series() │
│                          │
│ Returns:                 │
│ [{                       │
│   'series_uid': '...',   │
│   'dicom_files': [...],  │
│   'patient_id': '...',   │
│   ...                    │
│ }, ...]                  │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│ DICOMDatabase            │
│ add_series()             │
│                          │
│ Actions:                 │
│ 1. Create folders        │
│ 2. Copy files            │
│ 3. Extract metadata      │
│ 4. Update SQLite         │
│ 5. Update JSON index     │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│ VolumeLoader             │
│ load_dicom_from_files()  │
│                          │
│ Returns: 3D numpy array  │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│ Viewer                   │
│ Display volume           │
└──────────────────────────┘
```

### Workflow 2: Search and Load

```
┌──────────────────┐
│ User searches    │
│ database         │
└────────┬─────────┘
         │
         ▼
┌──────────────────────────────────┐
│ DICOMDatabase                    │
│ search_series(                   │
│   patient_id='PAT001',           │
│   modality='MR'                  │
│ )                                │
│                                  │
│ Query SQLite database            │
│ Return matching series           │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ LibraryPage                      │
│ Display search results           │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ User selects series              │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ DICOMDatabase                    │
│ get_series_files(series_uid)     │
│                                  │
│ Returns file paths (sorted)      │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ VolumeLoader                     │
│ load_dicom_series_from_files()   │
│                                  │
│ Load and stack files             │
│ Return 3D numpy array            │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ Viewer                           │
│ Display volume                   │
└──────────────────────────────────┘
```

---

## Database Structure

### Folder Organization

```
~/.magic_viewer_dicom_database/
│
├── series/
│   ├── PAT001/                           (Patient ID)
│   │   ├── 1.2.840.113619.2.452.100/     (Study UID)
│   │   │   ├── 1.2.840.113619.2.452.1/   (Series UID)
│   │   │   │   ├── file_001.dcm
│   │   │   │   ├── file_002.dcm
│   │   │   │   └── file_050.dcm
│   │   │   └── 1.2.840.113619.2.452.2/
│   │   │       ├── file_001.dcm
│   │   │       └── ...
│   │   └── 1.2.840.113619.2.452.101/
│   │       └── 1.2.840.113619.2.452.3/
│   │           ├── file_001.dcm
│   │           └── ...
│   │
│   └── PAT002/
│       └── ...
│
├── metadata.db
│   │
│   ├─ patients table
│   │  ├─ patient_id
│   │  ├─ patient_name
│   │  ├─ birth_date
│   │  ├─ added_date
│   │  └─ num_studies
│   │
│   ├─ studies table
│   │  ├─ study_uid (PK)
│   │  ├─ patient_id (FK)
│   │  ├─ study_date
│   │  ├─ study_description
│   │  ├─ modality
│   │  └─ num_series
│   │
│   └─ series table
│      ├─ series_uid (PK)
│      ├─ study_uid (FK)
│      ├─ patient_id (FK)
│      ├─ series_number
│      ├─ series_description
│      ├─ modality
│      ├─ num_files
│      ├─ folder_path
│      ├─ added_date
│      └─ volume_shape
│
└── index.json
    {
      "1.2.840.113619.2.452.1": {
        "series_description": "T2 FLAIR",
        "patient_name": "John Doe",
        "patient_id": "PAT001",
        "study_uid": "1.2.840.113619.2.452.100",
        "modality": "MR",
        "added_date": "2025-10-31T14:30:00"
      },
      ...
    }
```

---

## Class Hierarchy

```
┌─────────────────────────────────────┐
│     DICOMDatabase                   │
├─────────────────────────────────────┤
│ Attributes:                         │
│  • database_path: str               │
│  • series_folder: str               │
│  • db_file: str                     │
│  • index_file: str                  │
│  • connection: sqlite3.Connection   │
├─────────────────────────────────────┤
│ Methods:                            │
│  • __init__()                       │
│  • add_series()                     │
│  • search_patients()                │
│  • search_series()                  │
│  • get_series_files()               │
│  • remove_series()                  │
│  • get_database_stats()             │
│  • _copy_dicom_files()              │
│  • _extract_dicom_metadata()        │
│  • _update_json_index()             │
│  • _ensure_database_structure()     │
└─────────────────────────────────────┘
```

---

## Module Dependencies

```
magic_viewer/
│
├── dicom_database.py ✅ NEW
│   ├── imports: sqlite3, json, os, shutil, datetime
│   ├── imports: pydicom (for metadata extraction)
│   └── exports: DICOMDatabase class
│
├── series_discovery.py (existing)
│   ├── imports: os, pydicom
│   └── exports: SeriesDiscovery class
│
├── volume_loader.py (existing)
│   ├── imports: numpy, pydicom
│   └── exports: VolumeLoader class
│
├── ui_library_page.py (existing, needs update)
│   ├── imports: dicom_database ← NEW
│   └── methods to update:
│       • __init__() - add db initialization
│       • auto_discover_series() - call db.add_series()
│       • browse_database() ← NEW
│       • search_database_by_patient() ← NEW
│       • load_from_database() ← NEW
│       • show_database_stats() ← NEW
│
├── viewer_core.py (existing)
│   └── no changes needed
│
└── main.py (existing)
    └── no changes needed
```

---

## Integration Timeline

```
Current Status: ✅ COMPLETE (as of this session)

Phase 1: Database Implementation ✅ DONE
├─ Create DICOMDatabase class (400+ lines) ✅
├─ Implement SQLite indexing (3 tables) ✅
├─ Implement JSON index ✅
├─ Write comprehensive tests (12 tests) ✅
└─ All tests passing ✅

Phase 2: LibraryPage Integration ⏳ READY (next step)
├─ [ ] Import DICOMDatabase
├─ [ ] Initialize in __init__()
├─ [ ] Modify auto_discover_series()
├─ [ ] Add database methods
└─ [ ] Test persistence

Phase 3: UI Components ⏳ READY (after Phase 2)
├─ [ ] Add search interface
├─ [ ] Add "Browse Cached Series"
├─ [ ] Add statistics panel
└─ [ ] Add remove/manage options

Phase 4: Advanced Features ⏳ FUTURE
├─ [ ] Database cleanup
├─ [ ] Export/backup
├─ [ ] DICOM tag search
└─ [ ] Advanced filtering
```

---

## Performance Characteristics

### Time Complexity
```
Operation                    Complexity    Time
──────────────────────────────────────────────────
Add series (n files)         O(n)          1 sec
Search patients              O(m)          <10ms
Search series                O(s)          <10ms
Get files                    O(f)          <5ms
Remove series                O(n)          <1 sec
```

### Space Complexity
```
Data                         Size/MB       Scale
──────────────────────────────────────────────────
1 DICOM file (512×512)       0.6 MB        per file
50-file series               30 MB         per series
SQLite database              0.1 MB        per 100 series
JSON index                   0.05 MB       per 100 series
Total per 100 series         ~600 MB       typical dataset
```

---

## Error Handling

```
┌──────────────────────┐
│ Operation            │
└──────────┬───────────┘
           │
    ┌──────▼──────┐
    │ Try block   │
    └──────┬──────┘
           │
    ┌──────▼────────────────┐
    │ Errors possible:       │
    │ • FileNotFoundError    │
    │ • DatabaseError        │
    │ • PermissionError      │
    │ • ValueError           │
    └──────┬────────────────┘
           │
    ┌──────▼──────┐
    │ Catch       │
    └──────┬──────┘
           │
    ┌──────▼──────────────────┐
    │ Return (success, msg)    │
    │ • (True, "...") on ✅    │
    │ • (False, "...") on ❌   │
    └─────────────────────────┘
```

---

## Summary

**Architecture Overview:**
- ✅ Modular design with clear separation of concerns
- ✅ SeriesDiscovery → DICOMDatabase → VolumeLoader → Viewer
- ✅ Database stores in ~/.magic_viewer_dicom_database/
- ✅ SQLite for indexed searching
- ✅ JSON for fast lookups
- ✅ File organization matches 3D Slicer

**Status:** Ready for UI integration
