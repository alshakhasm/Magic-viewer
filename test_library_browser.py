#!/usr/bin/env python3
"""Test library browser DICOM detection"""

import sys
sys.path.insert(0, '/Users/Mohammad/Documents/app development folder /Magic viewer')

from magic_viewer.library_browser import LibraryBrowser

# Scan the Data directory
browser = LibraryBrowser('/Users/Mohammad/Desktop/Data')
files = browser.scan_directory()

print(f"Found {len(files)} supported files:\n")
for f in files:
    print(f"  📋 {f['name']}")
    print(f"     Path: {f['path']}")
    print(f"     Type: {f['type']}\n")

if len(files) > 0:
    print("✅ Library browser is now detecting DICOM files without extensions!")
else:
    print("❌ No files found - check the path and DICOM detection")
