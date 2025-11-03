"""Navigator module wrapper for Magic Viewer NavigatorPanel."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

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

    def show_loaded_series_from_file(self, file_info: dict | None) -> None:
        """Display only the currently loaded series in the navigator."""
        if not file_info:
            self.clear()
            return

        path = file_info.get("path", "")
        series_info = dict(file_info.get("series_info") or {})

        patient_name = file_info.get("patient_name") or series_info.get("PatientName") or "Unknown Patient"
        patient_id = file_info.get("patient_id") or series_info.get("PatientID") or "--"

        series_desc = file_info.get("series_description") or series_info.get("SeriesDescription")
        if not series_desc:
            series_desc = Path(path).stem or "Series"

        study_desc = file_info.get("study_description") or series_info.get("StudyDescription") or "Study"
        study_date = file_info.get("study_date") or series_info.get("StudyDate") or ""
        modality = file_info.get("modality") or series_info.get("Modality") or ""
        num_slices = file_info.get("num_slices") or series_info.get("NumSlices") or 0

        series_uid = (
            file_info.get("series_uid")
            or series_info.get("SeriesInstanceUID")
            or f"series::{Path(path).stem or uuid4().hex[:8]}"
        )
        study_uid = (
            file_info.get("study_uid")
            or series_info.get("StudyInstanceUID")
            or f"study::{series_uid}"
        )

        record = {
            "SeriesInstanceUID": series_uid,
            "SeriesDescription": series_desc,
            "StudyInstanceUID": study_uid,
            "StudyDescription": study_desc,
            "StudyDate": study_date,
            "PatientName": patient_name,
            "PatientID": patient_id,
            "PatientBirthDate": series_info.get("PatientBirthDate", ""),
            "Modality": modality,
            "NumSlices": num_slices,
            "path": path,
            "visible": True,
        }

        records = {series_uid: record}
        root = build_subject_hierarchy(records)
        self.records = records
        self.panel.populate(root, records)

    def clear(self) -> None:
        """Clear navigator tree."""
        self.records = {}
        self.panel.tree.clear()

    def widget(self) -> NavigatorPanel:
        return self.panel
