"""
Snapshot functionality for annotated screenshots
"""

from datetime import datetime
from .file_io import FileIO


class Snapshot:
    """Handle annotated screenshots with metadata"""

    def __init__(self, plotter):
        self.plotter = plotter
        self.snapshots = []

    def take_snapshot(self, notes=""):
        """Take snapshot with optional notes"""
        timestamp = datetime.now().isoformat()
        filename = f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"

        snapshot_data = {
            "timestamp": timestamp,
            "filename": filename,
            "notes": notes,
            "camera_position": None,  # Will be set by viewer
        }

        filepath = FileIO.export_screenshot(self.plotter, filename)
        if filepath:
            snapshot_data["filepath"] = filepath
            self.snapshots.append(snapshot_data)
            return snapshot_data
        return None

    def get_all_snapshots(self):
        """Get all taken snapshots"""
        return self.snapshots
