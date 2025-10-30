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

    def scan_directory(self, path=None):
        """Recursively scan directory for supported files"""
        if path is None:
            path = self.root_path

        self.files = []
        for root, dirs, files in os.walk(path):
            for file in files:
                _, ext = os.path.splitext(file)
                if (
                    ext.lower() in self.SUPPORTED_VOLUMES
                    or ext.lower() in self.SUPPORTED_SEGMENTATIONS
                ):
                    full_path = os.path.join(root, file)
                    self.files.append(
                        {
                            "name": file,
                            "path": full_path,
                            "type": "volume"
                            if ext.lower() in self.SUPPORTED_VOLUMES
                            else "segmentation",
                        }
                    )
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
