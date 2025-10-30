"""
Magic Viewer - High-performance surgical volume viewer
A lightweight, focused viewer for CT/MRI/DICOM volumes and segmentations
"""

__version__ = "0.1.0"
__author__ = "Mohammad"

from .viewer_core import ViewerCore
from .session_state import SessionState

__all__ = ["ViewerCore", "SessionState"]
