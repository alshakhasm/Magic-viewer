# 📚 Library Page - Visual Layout Guide

## Main Application Layout

```
┌─────────────────────────────────────────────────────────────────┐
│                    🎬 Magic Viewer                             │
│                  Medical Imaging Suite                          │
└─────────────────────────────────────────────────────────────────┘
│ 📚 Library Browser │ 👁️ DICOM Viewer │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────┐  ┌─────────────────────────┐ │
│  │     LEFT PANEL (600px)        │  │   RIGHT PANEL (Flex)   │ │
│  │                               │  │                         │ │
│  │ [📁 Browse] [🔄 Refresh]    │  │ 📋 File Information     │ │
│  │                               │  │                         │ │
│  │ 🔍 Search Files:             │  │ File Path:              │ │
│  │ ┌───────────────────────────┐│  │ ┌─────────────────────┐ │ │
│  │ │ Type filename...          ││  │ │ /path/to/file.dcm  │ │ │
│  │ └───────────────────────────┘│  │ └─────────────────────┘ │ │
│  │                               │  │                         │ │
│  │ 📊 Filter by Type:           │  │ 📊 Metadata:            │ │
│  │ ┌─────────────────────────┐  │  │ ┌─────────────────────┐ │ │
│  │ │ All Files        ▼     │  │  │ │ Filename: ...       │ │ │
│  │ │ DICOM (.dcm)           │  │  │ │ Size: X.XX MB       │ │ │
│  │ │ NRRD (.nrrd)           │  │  │ │ Extension: .dcm     │ │ │
│  │ │ NIfTI (.nii)           │  │  │ │ Modified: 2025-...  │ │ │
│  │ │ STL/VTK (.stl)         │  │  │ │                     │ │ │
│  │ └─────────────────────────┘  │  │ └─────────────────────┘ │ │
│  │                               │  │                         │ │
│  │ 📂 File Tree:                │  │ ⚡ Actions:             │ │
│  │ ┌─────────────────────────┐  │  │ ┌─────────────────────┐ │ │
│  │ │ 📁 Folder1              │  │  │ │ ▶️ Load File        │ │ │
│  │ │ ├─ 📄 file1.dcm  Volumе │  │  │ └─────────────────────┘ │ │
│  │ │ ├─ 📄 file2.nii Volume  │  │  │ ┌─────────────────────┐ │ │
│  │ │ 📁 Folder2              │  │  │ │ 👁️ Preview Metadata │ │ │
│  │ │ ├─ 📄 file3.dcm Volume  │  │  │ └─────────────────────┘ │ │
│  │ │ ├─ 📄 model.stl Segment │  │  │ ┌─────────────────────┐ │ │
│  │ └─────────────────────────┘  │  │ │ 📋 Copy Path       │ │ │
│  │                               │  │ └─────────────────────┘ │ │
│  │ ⏰ Recent Files:              │  │                         │ │
│  │ ┌─────────────────────────┐  │  │ 📡 Status:              │ │
│  │ │ 📄 latest.dcm   TODAY   │  │  │ ┌─────────────────────┐ │ │
│  │ │ 📄 recent.nii   YTD     │  │  │ │ ✅ File selected    │ │ │
│  │ │ 📄 backup.dcm   LAST WK │  │  │ │ ⏳ Loading...       │ │ │
│  │ └─────────────────────────┘  │  │ │ ✅ Loaded success   │ │ │
│  │                               │  │ │ ❌ Error message    │ │ │
│  └──────────────────────────────┘  │ └─────────────────────┘ │ │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## Color Scheme

```
Background:     #1a1a1a (Very Dark Gray)
Surface:        #242424 (Darker Panels)
Primary Text:   #00d084 (Bright Green) ◄── Used for text labels
Secondary Text: #00a860 (Dark Green)   ◄── Used for button backgrounds
Accents:        #d4af37 (Golden)       ◄── Used for titles, borders, highlights
Borders:        #2d2d2d (Subtle)

Font: Menlo (Monospace)
```

## State Indicators (Emoji Status)

```
✅ - Success/Complete action
❌ - Error/Failed operation
⏳ - Loading/In progress
🔍 - Searching/Filtering
📁 - File browser/Folder
📄 - File item
📂 - File tree
🔄 - Refresh/Reload
📊 - Metadata/Information
⚡ - Actions available
🎬 - Main application
👁️ - Viewer component
📚 - Library component
```

## Workflow

```
User Opens App
    ↓
Shows Library Browser Tab (default)
    ↓
User clicks [📁 Browse]
    ↓
Selects folder
    ↓
[🔄 Refresh] scans directory
    ↓
Files appear in tree, recent files listed
    ↓
User clicks file in tree
    ↓
File selected → Path shown → Metadata displayed
    ↓
User clicks [▶️ Load File]
    ↓
File loading starts
    ↓
File loads successfully
    ↓
Auto-switches to Viewer tab
    ↓
Can now view in multi-plane DICOM viewer
    ↓
Can return to Library tab to load another file
```

## Key Features by Component

### Library Browser (Left Panel)
- ✅ Hierarchical file tree grouped by folder
- ✅ Search filtering by filename
- ✅ Type filtering (DICOM, NRRD, NIfTI, STL)
- ✅ Recent files quick access
- ✅ Folder browsing with file dialog

### Metadata Display (Right Panel)
- ✅ Selected file path
- ✅ File size, type, modification date
- ✅ DICOM-specific metadata (Patient, Modality, Series)
- ✅ Read-only metadata display
- ✅ Copy path to clipboard

### Actions (Right Panel)
- ✅ Load selected file (with backend integration)
- ✅ Preview detailed metadata
- ✅ Copy file path
- ✅ Status logging with history

### Integration
- ✅ Tab switching (Library ↔ Viewer)
- ✅ File selection signals
- ✅ Series loaded signals
- ✅ Status communication
- ✅ Auto-tab-switch on load

## Files Created

```
✨ New Files:
  └─ magic_viewer/ui_library_page.py      (500+ lines) - Main library UI
  └─ magic_viewer/ui_main_app.py          (200+ lines) - Integrated app
  └─ test_library_page.py                 (50+ lines)  - Library test launcher
  └─ test_magic_viewer_app.py             (50+ lines)  - Main app launcher

🔄 Updated Files:
  └─ magic_viewer/ui_dicom_viewer.py      - Added log_status() method
  └─ launcher.sh                           - Points to new integrated app
```

## Theme Application

Every component styled with:
- Dark background (#242424 for panels, #1a1a1a for main)
- Green text (#00d084) for primary content
- Golden accents (#d4af37) for titles and highlights
- Green hover states for buttons
- Monospace Menlo font throughout
- Subtle borders (#2d2d2d) for definition
- No hard edges - all 4px border-radius

Result: Professional, cohesive medical imaging UI with consistent design language.
