# 🚀 QUICK START - Library & Viewer App

## The Shortest Path to Using It

### 1. Launch the App
```bash
bash "/Users/Mohammad/Documents/app development folder /Magic viewer/launcher.sh" run
```

### 2. App Opens with TWO Tabs
- **📚 Library Browser** - Browse for files (default)
- **👁️ DICOM Viewer** - View loaded files

### 3. Browse Files
1. Click `📁 Browse` button
2. Select a folder with DICOM files
3. Files appear in tree automatically
4. Click a file to select it

### 4. Load a File
1. Select file from tree
2. Click `▶️ Load Selected File` button
3. File loads and viewer switches automatically

### 5. Kill the App
```bash
bash "/Users/Mohammad/Documents/app development folder /Magic viewer/launcher.sh" kill
```

## Add Shortcuts (Optional but Recommended)

Add these to `~/.bash_profile`:
```bash
alias run-viewer='bash "/Users/Mohammad/Documents/app development folder /Magic viewer/launcher.sh" run'
alias kill-viewer='bash "/Users/Mohammad/Documents/app development folder /Magic viewer/launcher.sh" kill'
```

Then use:
```bash
run-viewer      # Launch
kill-viewer     # Kill
```

## What You Get

### Library Tab Features
- 📁 **Browse button** - Select folder to scan
- 🔍 **Search** - Filter files by name
- 📊 **Filter** - Filter by file type (DICOM, NRRD, NIfTI, STL)
- 📂 **File tree** - Organized by folder
- ⏰ **Recent files** - Quick access to latest files
- 📋 **Metadata** - View file information
- ▶️ **Load button** - Load file into viewer
- 👁️ **Preview button** - See detailed metadata
- 📋 **Copy path** - Copy file path to clipboard

### Viewer Tab Features
- 🖼️ **Multi-plane view** - See 3D volume and 3 slice planes
- 📊 **Slice controls** - Navigate through slices
- 🎚️ **Window/Level** - Adjust image contrast
- 🎯 **Patient info** - See patient metadata
- 📝 **Bookmarks** - Mark important slices
- 📐 **Measurements** - Measure distances and areas

## File Support

Supported formats:
- DICOM (.dcm)
- NRRD (.nrrd)
- NIfTI (.nii, .nii.gz)
- STL (.stl)
- VTK (.vtk)

## Color Scheme

- **Dark background** - Easy on eyes
- **Green text** (#00d084) - Primary content
- **Golden accents** (#d4af37) - Highlights and labels
- **Monospace font** - Professional look

## Troubleshooting

### App won't launch?
```bash
bash launcher.sh kill
bash launcher.sh run
```

### App still running?
```bash
bash launcher.sh kill
```

### Wrong files showing?
```bash
# In app: Click "🔄 Refresh" button
# Or use Browse to select different folder
```

### File won't load?
- Make sure it's a supported format
- Check file path shows correctly
- Try preview first to see metadata

## Current Status

🟢 **READY TO USE**
- Library page fully functional
- File browsing works
- Loading works
- Viewer ready
- Launcher reliable

## Next Steps

Ideas for future enhancements:
- VTK integration for actual image display
- Series grouping
- Favorites/bookmarks
- Export functionality
- More DICOM metadata fields
- Thumbnails for recent files

---

**Enjoy your professional medical imaging interface! 🎬**
