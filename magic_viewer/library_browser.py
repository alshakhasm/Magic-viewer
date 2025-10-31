"""
Library Browser - Local-only folder scanner for files
"""

import os
from pathlib import Path


class LibraryBrowser:
    """Browse and manage local file library"""

    SUPPORTED_VOLUMES = [".dcm", ".nrrd", ".nii", ".nii.gz"]
    SUPPORTED_SEGMENTATIONS = [".stl", ".vtk", ".seg.nrrd"]

    def __init__(self, root_path=None):
        self.root_path = root_path or os.path.expanduser("~/Documents")
        self.files = []

    @staticmethod
    def is_dicom_file(file_path):
        """Check if file is DICOM by magic bytes (DICM at offset 128)"""
        try:
            with open(file_path, 'rb') as f:
                f.seek(128)
                magic = f.read(4)
                return magic == b'DICM'
        except Exception:
            return False

    def scan_directory(self, path=None):
        """Recursively scan directory for supported files"""
        if path is None:
            path = self.root_path

        self.files = []
        for root, dirs, files in os.walk(path):
            for file in files:
                full_path = os.path.join(root, file)
                _, ext = os.path.splitext(file)
                
                # Check extension first (standard formats)
                if (
                    ext.lower() in self.SUPPORTED_VOLUMES
                    or ext.lower() in self.SUPPORTED_SEGMENTATIONS
                ):
                    file_type = "volume" if ext.lower() in self.SUPPORTED_VOLUMES else "segmentation"
                    self.files.append({
                        "name": file,
                        "path": full_path,
                        "type": file_type,
                    })
                # Check magic bytes for DICOM files (with or without proper extension)
                elif self.is_dicom_file(full_path):
                    self.files.append({
                        "name": file,
                        "path": full_path,
                        "type": "volume",
                    })
        return self.files

    def get_files_by_type(self, file_type):
        """Get files filtered by type ('volume' or 'segmentation')"""
        return [f for f in self.files if f["type"] == file_type]

    def get_recent_files(self, limit=10):
        """Get most recently modified files"""
        sorted_files = sorted(
            self.files, key=lambda f: os.path.getmtime(f["path"]), reverse=True
        )
        return sorted_files[:limit]
