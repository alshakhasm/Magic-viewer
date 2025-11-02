"""Navigator module wrapper for Magic Viewer NavigatorPanel."""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QWidget

from .navigator_panel import NavigatorPanel
from .navigator_model import build_subject_hierarchy, flatten_hierarchy
from .library_persistence import LibraryPersistence


class NavigatorModule(QObject):
    """High-level navigator controller used by the UI to drive the subject hierarchy."""

    series_activated = Signal(dict)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.panel = NavigatorPanel()
        self.panel.series_activated.connect(self.series_activated.emit)
        self.records = {}

    def load_from_library(self):
        records = LibraryPersistence.load_library_state()
        root = build_subject_hierarchy(records)
        mapping = flatten_hierarchy(root)
        self.records = records
        self.panel.populate(root, records)
        return mapping

    def widget(self) -> NavigatorPanel:
        return self.panel
