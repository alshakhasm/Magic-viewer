"""
Session state management - Save and load project state
"""

import json
from datetime import datetime
from .slice_nodes import SliceNode


class SessionState:
    """Manage complete session state including volumes, segmentations, and settings"""

    def __init__(self):
        self.session_name = "Untitled"
        self.created_at = datetime.now().isoformat()
        self.last_modified = datetime.now().isoformat()
        self.volume_path = None
        self.segmentations = []
        self.slice_nodes = []
        self.camera_views = {}
        self.active_preset = "Bone"
        self.clipping_planes = []

    def add_segmentation(self, seg_path):
        """Add segmentation file path"""
        if seg_path not in self.segmentations:
            self.segmentations.append(seg_path)

    def add_slice_node(self, node):
        """Add slice node"""
        self.slice_nodes.append(node.to_dict())

    def save_session(self, filepath):
        """Save session to .magic_session.json file"""
        session_data = {
            "session_name": self.session_name,
            "created_at": self.created_at,
            "last_modified": datetime.now().isoformat(),
            "volume_path": self.volume_path,
            "segmentations": self.segmentations,
            "slice_nodes": self.slice_nodes,
            "camera_views": self.camera_views,
            "active_preset": self.active_preset,
            "clipping_planes": self.clipping_planes,
        }
        try:
            with open(filepath, "w") as f:
                json.dump(session_data, f, indent=2)
            print(f"Session saved: {filepath}")
            return filepath
        except Exception as e:
            print(f"Error saving session: {e}")
            return None

    @staticmethod
    def load_session(filepath):
        """Load session from .magic_session.json file"""
        try:
            with open(filepath, "r") as f:
                session_data = json.load(f)

            session = SessionState()
            session.session_name = session_data.get("session_name", "Untitled")
            session.created_at = session_data.get("created_at", "")
            session.volume_path = session_data.get("volume_path")
            session.segmentations = session_data.get("segmentations", [])
            session.camera_views = session_data.get("camera_views", {})
            session.active_preset = session_data.get("active_preset", "Bone")
            session.clipping_planes = session_data.get("clipping_planes", [])

            # Restore slice nodes
            session.slice_nodes = [
                SliceNode.from_dict(node).to_dict()
                for node in session_data.get("slice_nodes", [])
            ]

            print(f"Session loaded: {filepath}")
            return session
        except Exception as e:
            print(f"Error loading session: {e}")
            return None
