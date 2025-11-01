# 🎯 Two-Step Workflow: Library & Workspace

## Overview

Magic Viewer now implements a clear two-step process:

### **STEP 1️⃣: Add Folder to Library**
- Click **📂 "Add Folder to Library"** button (golden color)
- Select a folder containing DICOM files
- System scans directory and discovers all supported files
- Files appear in the **File Tree** on the left panel
- Status shows: `✅ STEP 1 COMPLETE: Added folder to library: /path/to/folder`

### **STEP 2️⃣: Load to Workspace**
- Select a file from the **File Tree**
- View file metadata in the right panel
- Click **▶️ "Load to Workspace"** button (green color)
- File loads into the **Viewer** tab with images displayed
- Status shows: `✅ STEP 2 COMPLETE: File loaded to workspace! Switching to Viewer tab...`

---

## UI Changes

### Left Panel (Library)
```
┌─────────────────────────────────┐
│ 📂 STEP 1: Add Folder to Library│ ← Instruction banner
│ Click 'Browse Folder'...         │
│ ────────────────────────────────│
│ ▶️  STEP 2: Select & Load       │
│ Select file, then 'Load to...   │
└─────────────────────────────────┘

📁 Browse | 🔄 Refresh              ← Header buttons

🔍 Search Files:
[Type filename...]

📊 Filter by Type:
[All Files ▼]

📂 File Tree:
├─ Series0001/
│  ├─ 📋 1.2.840...860.1
│  ├─ 📋 1.2.840...862.2
│  └─ 📋 1.2.840...865.3
├─ Series0002/
│  ├─ 📋 [File]
│  └─ 📋 [File]
└─ ...

⏰ Recent Files:
[Recent list]
```

### Right Panel (Actions)
```
📋 File Information

File Path:
[/path/to/file]

📊 Metadata:
[File details displayed here]

⚡ Actions:
┌──────────────────────────────┐
│ 📂 Add Folder to Library     │ ← STEP 1
└──────────────────────────────┘
       ↓
  [Select file]
       ↓
┌──────────────────────────────┐
│ ▶️  Load to Workspace        │ ← STEP 2
└──────────────────────────────┘

👁️  Preview Metadata
📋 Copy Path
```

---

## File Detection (Library Scanning)

The library scanner now detects files using:

1. **Extension Checking** (Standard formats)
   - `.dcm` - DICOM with extension
   - `.nii`, `.nii.gz` - NIfTI files
   - `.nrrd` - NRRD files

2. **Magic Byte Detection** (All other files)
   - Reads offset 128-132 to find DICOM magic bytes: `DICM`
   - Handles DICOM files without proper extensions
   - Examples: `.1`, `.2`, `.211`, `1.2.840.113619.2.452.3...`

Result: **440+ DICOM files** now discoverable in test Data folder

---

## Status Messages

### STEP 1 Workflow
```
1. Click "📂 Add Folder to Library"
   ↓
2. "⏳ STEP 1: Found 440 files. Now select a file..."
   ↓
3. "✅ STEP 1 COMPLETE: Added folder to library: /path"
```

### STEP 2 Workflow
```
1. Select file in tree
   ↓
2. Click "▶️  Load to Workspace"
   ↓
3. "⏳ STEP 2: Loading file.dcm to workspace..."
   ↓
4. "✅ STEP 2 COMPLETE: File loaded! Switching to Viewer..."
   ↓
5. Viewer tab activates with images displayed
```

---

## Visual Indicators

| Element | Color | Meaning |
|---------|-------|---------|
| 📂 Add Folder | #d4af37 (Gold) | Library management (STEP 1) |
| ▶️  Load to Workspace | #00d084 (Green) | Data loading (STEP 2) |
| 📂 Folders | #d4af37 | Directory entry |
| 📋 Files | #00d084 | DICOM file ready to load |
| 👁️  Preview | Gray | Utility button |
| 📋 Copy Path | Gray | Utility button |

---

## Implementation Details

### Updated Files:
1. **`library_browser.py`**
   - Added `is_dicom_file()` static method for magic byte detection
   - Updated `scan_directory()` to check all files for DICOM magic bytes

2. **`ui_library_page.py`**
   - Added instruction banner explaining both steps
   - Renamed "Load Selected File" → "Load to Workspace"
   - Added "Add Folder to Library" button with golden highlight
   - Updated status messages to show step progression
   - Two-button workflow: Discover → Load

---

## Workflow Benefits

✅ **Clear Process**: Users understand what files are available before loading
✅ **Batch Scanning**: Discover hundreds of files at once
✅ **File Preview**: See metadata before loading
✅ **Organized**: Library maintains all discovered files
✅ **Efficient Loading**: Only load what you need to workspace
✅ **Flexibility**: Add multiple folders to library, work with one at a time

---

## Next Steps

Users should:
1. Click **"📂 Add Folder to Library"** to scan a data folder
2. Watch the status bar for completion message
3. Browse files in the left panel
4. Select desired file to preview metadata
5. Click **"▶️  Load to Workspace"** to open in viewer
6. Use slice controls to navigate loaded data
