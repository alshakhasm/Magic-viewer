#!/usr/bin/env python3
"""
Test the two-step workflow:
1. Library scanning (discover files)
2. Workspace loading (load selected file)
"""

import sys
sys.path.insert(0, '/Users/Mohammad/Documents/app development folder /Magic viewer')

from magic_viewer.library_browser import LibraryBrowser
from magic_viewer.loader import FileLoader

print("=" * 60)
print("🎯 TWO-STEP WORKFLOW TEST")
print("=" * 60)

# STEP 1: Add Folder to Library (Discover Files)
print("\n" + "📂 STEP 1: ADD FOLDER TO LIBRARY".center(60, "─"))
print()

library = LibraryBrowser('/Users/Mohammad/Desktop/Data')
print("🔍 Scanning directory: /Users/Mohammad/Desktop/Data")

files = library.scan_directory()
print(f"✅ STEP 1 COMPLETE: Found {len(files)} files\n")

# Show discovered files grouped by series
print("📋 Discovered Files (by Series):")
print("-" * 60)

series_map = {}
for f in files:
    series = f['path'].split('/')[-2]  # Get parent folder name
    if series not in series_map:
        series_map[series] = []
    series_map[series].append(f)

for series in sorted(series_map.keys()):
    print(f"  📁 {series}: {len(series_map[series])} files")
    if len(series_map[series]) <= 3:
        for f in series_map[series][:3]:
            print(f"      📋 {f['name'][:50]}")
    else:
        for f in series_map[series][:2]:
            print(f"      📋 {f['name'][:50]}")
        print(f"      ... and {len(series_map[series]) - 2} more")

# STEP 2: Load to Workspace (Select and Load)
print("\n" + "▶️  STEP 2: LOAD TO WORKSPACE".center(60, "─"))
print()

# Pick first file from first series
first_series_files = list(series_map.values())[0]
selected_file = first_series_files[0]['path']

print(f"Selected file: {selected_file.split('/')[-1]}")
print(f"Full path: {selected_file}")
print()

print("⏳ Loading file to workspace...")
data = FileLoader.load_volume(selected_file)

if data is not None:
    print(f"✅ STEP 2 COMPLETE: File loaded successfully!")
    print()
    print(f"   Data shape: {data.shape}")
    print(f"   Data type: {data.dtype}")
    print(f"   Data range: [{data.min()}, {data.max()}]")
    print()
    print("   Status: Ready to display in Viewer tab")
else:
    print("❌ Failed to load file")

print("\n" + "=" * 60)
print("✅ TWO-STEP WORKFLOW TEST COMPLETE".center(60))
print("=" * 60)
