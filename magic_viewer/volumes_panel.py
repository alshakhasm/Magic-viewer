"""
Volume Management Panel - Display and manage loaded 3D volumes
3D Slicer-style DICOM database interface with Patients/Studies/Series tabs
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel,
    QTableWidgetItem, QPushButton, QTabWidget, QHeaderView, QAbstractItemView, QFileDialog, QSplitter,
    QTreeWidget, QTreeWidgetItem
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor
from datetime import datetime
import os
from pathlib import Path

from .widgets import ClearableTableWidget


class VolumesPanel(QFrame):
    """Panel to display and manage loaded volumes - 3D Slicer style"""
    
    volume_selected = Signal(dict)  # Emits volume info when selected
    volume_removed = Signal(str)     # Emits volume ID when removed
    study_load_requested = Signal(str)  # Emits a folder path to request loading a study
    study_load_to_viewer = Signal(dict)  # Emits volume_info to load in viewer workspace
    load_study_clicked_signal = Signal(str)  # Emits volume_id when Load Study button clicked
    
    def __init__(self):
        super().__init__()
        self.volumes = {}  # Dict of volume_id: volume_info
        self.selected_patient = None  # Track selected patient for cascading
        self.selected_study = None    # Track selected study for cascading
        self.init_ui()
    
    def init_ui(self):
        """Initialize volumes panel UI - 2 columns (Patients | Studies) focused on study metadata"""
        self.setStyleSheet("""
            QFrame {
                background-color: #121212;
                border: 1px solid #1f1f1f;
                border-radius: 6px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)
        
        # Header
        columns_splitter = QSplitter(Qt.Horizontal)
        columns_splitter.setStyleSheet("QSplitter::handle { background-color: #1f1f1f; }")
        
        # Header label (minimal height)
        header_label = QLabel("📚 DICOM Database")
        header_label.setFont(QFont("Menlo", 9, QFont.Bold))
        header_label.setStyleSheet("color: #8fffc3; padding: 0;")
        header_label.setFixedHeight(18)
        layout.addWidget(header_label)
        
        # Create horizontal splitter for 2 columns
        columns_splitter = QSplitter(Qt.Horizontal)
        columns_splitter.setStyleSheet("QSplitter::handle { background-color: #1f1f1f; }")
        
        # Create 2 columns
        self.patients_table = self._create_patients_tab()
        self.studies_table = self._create_studies_tab()
        self.series_table = self._create_series_tab()
        
        # Connect patient selection to update studies column
        self.patients_table.itemSelectionChanged.connect(self.on_patient_selected)
        
        # Connect study selection to load all series in that study
        self.studies_table.itemSelectionChanged.connect(self.on_study_selected)
        self.series_table.itemSelectionChanged.connect(self.on_series_selected)
        
        # Create column frames with headers
        patients_frame = self._create_column_frame("👤 Patient", self.patients_table)
        studies_frame = self._create_column_frame("📋 Studies", self.studies_table)
        series_frame = self._create_column_frame("🧬 Series", self.series_table)
        
        # Add columns to splitter
        columns_splitter.addWidget(patients_frame)
        columns_splitter.addWidget(studies_frame)
        columns_splitter.addWidget(series_frame)
        
        # Set equal widths
        columns_splitter.setStretchFactor(0, 1)
        columns_splitter.setStretchFactor(1, 1)
        columns_splitter.setStretchFactor(2, 1)
        
        layout.addWidget(columns_splitter)
        
        # Controls
        control_layout = QHBoxLayout()
        
        clear_btn = QPushButton("🗑️  Clear All")
        clear_btn.setMinimumHeight(28)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #294a43;
                color: #d0f5ea;
                border: 1px solid #3b6a60;
                border-radius: 4px;
                font-weight: bold;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #356258;
            }
            QPushButton:pressed {
                background-color: #21413a;
            }
        """)
        clear_btn.clicked.connect(self.clear_all)
        control_layout.addWidget(clear_btn)
        
        # Delete selected row button
        delete_btn = QPushButton("🗑️  Remove Selected")
        delete_btn.setMinimumHeight(28)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #5b2f35;
                color: #f6dada;
                border: 1px solid #7b3f47;
                border-radius: 4px;
                font-weight: bold;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #6d3a42;
            }
            QPushButton:pressed {
                background-color: #472328;
            }
        """)
        delete_btn.clicked.connect(self.delete_selected)
        control_layout.addWidget(delete_btn)

        # Load Study button - triggers a folder select and emits a signal
        load_study_btn = QPushButton("📂  Load Study")
        load_study_btn.setMinimumHeight(28)
        load_study_btn.setStyleSheet("""
            QPushButton {
                background-color: #2e8a6b;
                color: #0f1f1c;
                border: 1px solid #3fa784;
                border-radius: 4px;
                font-weight: bold;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #36a37d;
            }
            QPushButton:pressed {
                background-color: #207859;
            }
        """)
        load_study_btn.clicked.connect(self.load_study_clicked)
        control_layout.addWidget(load_study_btn)
        
        # Quick Load by Study ID button
        quick_load_btn = QPushButton("🔍  Quick Load by Study ID")
        quick_load_btn.setMinimumHeight(28)
        quick_load_btn.setStyleSheet("""
            QPushButton {
                background-color: #345a89;
                color: #e0ecff;
                border: 1px solid #4675b0;
                border-radius: 4px;
                font-weight: bold;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #3e6ca3;
            }
            QPushButton:pressed {
                background-color: #2a4c74;
            }
        """)
        quick_load_btn.clicked.connect(self.quick_load_study)
        control_layout.addWidget(quick_load_btn)
        
        control_layout.addStretch()
        layout.addLayout(control_layout)
    
    def _create_column_frame(self, title, table_widget):
        """Create a column frame with header and table"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #181818;
                border: 1px solid #0f3830;
                border-radius: 5px;
                margin: 2px;
                padding: 0px;
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Column header
        header = QLabel(title)
        header.setFont(QFont("Menlo", 12, QFont.Bold))
        header.setStyleSheet("""
            QLabel {
                color: #8fffc3;
                background-color: #0f2220;
                padding: 6px 8px;
                border-bottom: 1px solid #0f3830;
            }
        """)
        layout.addWidget(header)
        
        # Table
        layout.addWidget(table_widget)
        
        return frame
    
    def _create_table_style(self):
        """Create common table stylesheet"""
        return """
            QTableWidget {
                background-color: #151515;
                gridline-color: #1f1f1f;
                border: 1px solid #242424;
                border-radius: 4px;
                margin: 0px;
                padding: 0px;
            }
            QTableWidget::item {
                padding: 8px;
                color: #d0f5ea;
                font-family: Menlo;
                font-size: 11px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #1e463f;
                color: #e1fff4;
            }
            QHeaderView::section {
                background-color: #181818;
                color: #8fffc3;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #0f3830;
                font-weight: bold;
                font-family: Menlo;
                font-size: 11px;
            }
            QTableWidget::verticalHeader {
                background-color: #181818;
                color: #4d746c;
                width: 30px;
            }
        """
    
    def _create_patients_tab(self):
        """Create patients table"""
        table = ClearableTableWidget()
        table.setColumnCount(1)
        table.setHorizontalHeaderLabels(["Patient Name"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setStyleSheet(self._create_table_style())
        table.setMinimumHeight(250)
        table.verticalHeader().setDefaultSectionSize(34)
        return table
    
    def _create_studies_tab(self):
        """Create studies table - shows detailed study metadata"""
        table = ClearableTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels([
            "Study Description",
            "Date",
            "Study ID",
            "Series Count",
            "Total Slices"
        ])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)  # Description
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Date
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Study ID
        table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Series Count
        table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Total Slices
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setStyleSheet(self._create_table_style())
        table.setMinimumHeight(250)
        table.verticalHeader().setDefaultSectionSize(34)
        return table
    
    def _create_series_tab(self):
        """Create series/details table - shows series list"""
        table = ClearableTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["Series #", "Series Description", "Modality", "Size", "Count", "Date Added"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setStyleSheet(self._create_table_style())
        table.setMinimumHeight(250)
        table.verticalHeader().setDefaultSectionSize(34)
        return table
    
    def add_volume(self, volume_id, volume_info):
        """Add a loaded volume to the panel"""
        self.volumes[volume_id] = volume_info
        self.refresh_tables()
    
    def refresh_tables(self):
        """Refresh both tables with hierarchical display"""
        # Block signals during rebuild to avoid spurious selection events
        self.patients_table.blockSignals(True)
        
        # Clear existing rows
        self.patients_table.setRowCount(0)
        self.studies_table.setRowCount(0)
        self.series_table.setRowCount(0)
        
        if not self.volumes:
            self.patients_table.blockSignals(False)
            return
        
        # Populate Patients column (always all patients)
        self._populate_patients_table()
        
        # Re-enable signals
        self.patients_table.blockSignals(False)

        # Ensure no row is pre-selected; user chooses explicitly
        self._clear_table_selection()

    def _clear_table_selection(self):
        """Clear selection across all hierarchical tables and reset state."""
        self.patients_table.blockSignals(True)
        self.studies_table.blockSignals(True)
        self.series_table.blockSignals(True)

        self.patients_table.clearSelection()
        self.studies_table.clearSelection()
        self.series_table.clearSelection()

        self.patients_table.blockSignals(False)
        self.studies_table.blockSignals(False)
        self.series_table.blockSignals(False)

        self.selected_patient = None
        self.selected_study = None
    
    def _populate_patients_table(self):
        """Populate patients table with all unique patients"""
        # Organize data by patient
        patients_dict = {}
        for vol_id, vol_info in self.volumes.items():
            patient_name = vol_info.get('PatientName', 'Unknown')
            if patient_name not in patients_dict:
                patients_dict[patient_name] = {'count': 0}
            patients_dict[patient_name]['count'] += 1
        
        row = 0
        for patient_name, patient_data in sorted(patients_dict.items()):
            self.patients_table.insertRow(row)
            
            # Patient name only - studies shown in Studies column
            name_item = QTableWidgetItem(f"👤 {patient_name}")
            name_item.setForeground(QColor("#8fffc3"))
            name_item.setFont(QFont("Menlo", 11, QFont.Bold))
            self.patients_table.setItem(row, 0, name_item)
            
            row += 1
    
    def on_patient_selected(self):
        """Handle patient selection and display their studies"""
        # Clear studies table before populating
        self.studies_table.setRowCount(0)
        self.series_table.setRowCount(0)
        
        # Get selected patient
        selected = self.patients_table.selectedIndexes()
        if not selected:
            self.studies_table.setRowCount(0)
            self.series_table.setRowCount(0)
            self.selected_patient = None
            return
        
        row = selected[0].row()
        patient_item = self.patients_table.item(row, 0)
        if not patient_item:
            return
        
        patient_name = patient_item.text().replace("👤 ", "").strip()
        self.selected_patient = patient_name
        
        # Find all volumes for this patient
        patient_volumes = [
            (vol_id, vol_info) for vol_id, vol_info in self.volumes.items()
            if vol_info.get('PatientName', 'Unknown') == patient_name
        ]
        
        if not patient_volumes:
            return
        
        # Group volumes by StudyInstanceUID
        studies_map = {}
        
        for vol_id, vol_info in patient_volumes:
            study_uid = vol_info.get('StudyInstanceUID', 'unknown')
            
            if study_uid not in studies_map:
                studies_map[study_uid] = {
                    'vol_ids': [],
                    'study_desc': vol_info.get('StudyDescription', 'Unknown'),
                    'study_date': vol_info.get('StudyDate', ''),
                    'study_id': vol_info.get('StudyID', 'Unknown'),
                    'patient_name': vol_info.get('PatientName', 'Unknown'),
                    'series_count': 0,
                    'total_slices': 0,
                    'modalities': set(),
                }
            
            studies_map[study_uid]['vol_ids'].append(vol_id)
            studies_map[study_uid]['series_count'] += 1
            studies_map[study_uid]['total_slices'] += vol_info.get('NumSlices', 0)
            modality = vol_info.get('Modality', 'Unknown')
            if modality != 'Unknown':
                studies_map[study_uid]['modalities'].add(modality)
        
        # Sort by study date descending
        sorted_studies = sorted(studies_map.items(),
                              key=lambda x: x[1]['study_date'],
                              reverse=True)
        
        # Populate table - ONE ROW PER STUDY
        row = 0
        for study_uid, study_data in sorted_studies:
            self.studies_table.insertRow(row)
            
            # Column 0: Study Description
            study_desc = study_data['study_desc']
            desc_item = QTableWidgetItem(study_desc)
            desc_item.setForeground(QColor("#8fffc3"))
            self.studies_table.setItem(row, 0, desc_item)
            
            # Column 1: Study Date
            study_date = study_data['study_date']
            date_item = QTableWidgetItem(study_date)
            date_item.setForeground(QColor("#7fbfb1"))
            self.studies_table.setItem(row, 1, date_item)
            
            # Column 2: Study ID (extract just the study number from the UID)
            study_id = study_data['study_id']
            if study_id == 'Unknown' or not study_id:
                # Extract last segment from StudyInstanceUID as a readable study number
                study_id = study_uid.split('.')[-1] if study_uid and study_uid != 'unknown' else 'Unknown'
            id_item = QTableWidgetItem(study_id)
            id_item.setForeground(QColor("#6a8f88"))
            self.studies_table.setItem(row, 2, id_item)
            
            # Column 3: Series Count
            series_count = study_data['series_count']
            series_item = QTableWidgetItem(str(series_count))
            series_item.setForeground(QColor("#5d827b"))
            self.studies_table.setItem(row, 3, series_item)
            
            # Column 4: Total Slices
            total_slices = study_data['total_slices']
            slices_item = QTableWidgetItem(str(total_slices))
            slices_item.setForeground(QColor("#c6a86d"))
            self.studies_table.setItem(row, 4, slices_item)
            
            # Store ALL vol_ids for this study (for bulk selection)
            self.studies_table.item(row, 0).setData(Qt.UserRole, study_data['vol_ids'])
            
            # Store study metadata for reference
            self.studies_table.item(row, 0).setData(Qt.UserRole + 1, {
                'study_uid': study_uid,
                'modalities': ','.join(sorted(study_data['modalities'])) if study_data['modalities'] else 'Unknown',
                'total_slices': total_slices,
                'series_count': series_count,
            })
            
            row += 1

        # Leave studies unselected until user clicks
        self.studies_table.clearSelection()
        self.series_table.clearSelection()
    
    def on_series_selected(self):
        """Handle series selection"""
        pass
    
    def on_volume_selected(self):
        """Handle volume selection"""
        selected = self.tree.selectedItems()
        if selected:
            item = selected[0]
            vol_id = item.data(0, Qt.UserRole)
            
            if vol_id and vol_id in self.volumes:
                vol_info = self.volumes[vol_id]
                self.volume_selected.emit(vol_info)
    
    def on_study_selected(self):
        """Handle study selection - just track which study is selected"""
        try:
            selected_rows = self.studies_table.selectedIndexes()
            if not selected_rows:
                self.series_table.setRowCount(0)
                self.selected_study = None
                return

            row = selected_rows[0].row()
            study_item = self.studies_table.item(row, 0)
            if not study_item:
                self.series_table.setRowCount(0)
                self.selected_study = None
                return

            study_meta = study_item.data(Qt.UserRole + 1) or {}
            self.selected_study = study_meta.get('study_uid')
            vol_ids = study_item.data(Qt.UserRole)

            series_count = len(vol_ids) if isinstance(vol_ids, list) else 0
            study_desc = study_item.text()
            print(f"\n📚 Study Selected: {study_desc} ({series_count} series) - Click 'Load Study' to load all")

            self._populate_series_table(vol_ids)
        except Exception as e:
            pass

    def _populate_series_table(self, volume_ids):
        """Populate series table with series from selected study"""
        self.series_table.setRowCount(0)
        if not volume_ids:
            return

        # Sort volume IDs by series number for consistent ordering
        def _sort_key(vol_id):
            vol_info = self.volumes.get(vol_id, {})
            number = vol_info.get('SeriesNumber')
            try:
                return (0, int(number))
            except (TypeError, ValueError):
                return (1, str(number))

        for row, vol_id in enumerate(sorted(volume_ids, key=_sort_key)):
            vol_info = self.volumes.get(vol_id, {})
            self.series_table.insertRow(row)

            # Series number
            series_num = vol_info.get('SeriesNumber', 'N/A')
            num_item = QTableWidgetItem(str(series_num))
            num_item.setForeground(QColor("#8fffc3"))
            self.series_table.setItem(row, 0, num_item)

            # Series description
            series_desc = vol_info.get('SeriesDescription', 'Series')
            desc_item = QTableWidgetItem(series_desc)
            desc_item.setForeground(QColor("#cfeee4"))
            self.series_table.setItem(row, 1, desc_item)

            # Modality
            modality = vol_info.get('Modality', 'Unknown')
            modality_item = QTableWidgetItem(modality)
            modality_item.setForeground(QColor("#7fa9e6"))
            self.series_table.setItem(row, 2, modality_item)

            # Size (Y × X)
            size_text = "—"
            volume_shape = vol_info.get('VolumeShape')
            if isinstance(volume_shape, (list, tuple)) and len(volume_shape) >= 3:
                _, y_dim, x_dim = volume_shape[:3]
                size_text = f"{y_dim}×{x_dim}"
            elif isinstance(volume_shape, str) and 'x' in volume_shape.lower():
                size_text = volume_shape
            size_item = QTableWidgetItem(size_text)
            size_item.setForeground(QColor("#8aa19d"))
            self.series_table.setItem(row, 3, size_item)

            # Slice count
            num_slices = vol_info.get('NumSlices', 0)
            count_item = QTableWidgetItem(str(num_slices))
            count_item.setForeground(QColor("#c6a86d"))
            self.series_table.setItem(row, 4, count_item)

            # Date added
            added_on = vol_info.get('AddedOn', '')
            date_item = QTableWidgetItem(added_on)
            date_item.setForeground(QColor("#6a8f88"))
            self.series_table.setItem(row, 5, date_item)

            # Store volume ID for follow-up actions
            self.series_table.item(row, 0).setData(Qt.UserRole, vol_id)
    
    def delete_selected(self):
        """Delete selected row(s) from Studies column"""
        # Delete from studies table (selected series)
        selected_rows = self.studies_table.selectedIndexes()
        if selected_rows:
            row = selected_rows[0].row()
            study_item = self.studies_table.item(row, 0)
            if study_item:
                vol_ids = study_item.data(Qt.UserRole)
                if isinstance(vol_ids, list):
                    for vol_id in vol_ids:
                        if vol_id in self.volumes:
                            del self.volumes[vol_id]
                            self.volume_removed.emit(vol_id)
                    self.refresh_tables()
                    return
        
        # Fallback: delete from patients table
        selected_rows = self.patients_table.selectedIndexes()
        if selected_rows:
            row = selected_rows[0].row()
            patient_item = self.patients_table.item(row, 0)
            if patient_item:
                patient_name = patient_item.text().replace("👤 ", "").strip()
                # Remove all volumes for this patient
                vol_ids_to_remove = [
                    vol_id for vol_id, vol_info in self.volumes.items()
                    if vol_info.get('PatientName', 'Unknown') == patient_name
                ]
                for vol_id in vol_ids_to_remove:
                    del self.volumes[vol_id]
                    self.volume_removed.emit(vol_id)
                self.refresh_tables()
        
    def clear_all(self):
        """Clear all volumes"""
        vol_ids = list(self.volumes.keys())
        for vol_id in vol_ids:
            self.volume_removed.emit(vol_id)
        self.volumes.clear()
        self.refresh_tables()
    
    def remove_volume(self, volume_id):
        """Remove a volume"""
        if volume_id in self.volumes:
            del self.volumes[volume_id]
            self.refresh_tables()
    
    def get_volume_count(self):
        """Get number of loaded volumes"""
        return len(self.volumes)
    
    def get_patient_count(self):
        """Get number of unique patients"""
        patients = set()
        for vol_info in self.volumes.values():
            patient_name = vol_info.get('PatientName', 'Unknown')
            patients.add(patient_name)
        return len(patients)

    def load_study_clicked(self):
        """Load ALL series from the currently selected study"""
        try:
            # Get selected study row
            selected_rows = self.studies_table.selectedIndexes()
            if selected_rows:
                row = selected_rows[0].row()
                study_item = self.studies_table.item(row, 0)
                if study_item:
                    # Get all vol_ids for this study
                    vol_ids = study_item.data(Qt.UserRole)
                    
                    # Ensure vol_ids is a list
                    if isinstance(vol_ids, str):
                        vol_ids = [vol_ids]
                    elif not isinstance(vol_ids, list):
                        return
                    
                    if vol_ids:
                        study_desc = study_item.text()
                        print(f"\n📚 Loading all {len(vol_ids)} series from: {study_desc}")
                        
                        # Load all series in this study
                        for vol_id in vol_ids:
                            if vol_id in self.volumes:
                                self.load_study_clicked_signal.emit(vol_id)
                        
                        print(f"✅ All {len(vol_ids)} series loaded")
                        return
            
            # Fallback: try patients table - load first series
            selected_rows = self.patients_table.selectedIndexes()
            if selected_rows:
                row = selected_rows[0].row()
                patient_item = self.patients_table.item(row, 0)
                if patient_item:
                    patient_name = patient_item.text().replace("👤 ", "").strip()
                    # Find first series for this patient
                    for vol_id, vol_info in self.volumes.items():
                        if vol_info.get('PatientName', 'Unknown') == patient_name:
                            self.load_study_clicked_signal.emit(vol_id)
                            return
        
        except Exception:
            # Fail silently
            pass

    def quick_load_study(self):
        """Open dialog to search and load study by ID"""
        from PySide6.QtWidgets import QDialog, QLineEdit, QMessageBox
        
        # Create a simple input dialog
        dialog = QDialog(self)
        dialog.setWindowTitle("Quick Load Study")
        dialog.setStyleSheet("""
            QDialog {
                background-color: #1a1a1a;
            }
            QLineEdit {
                background-color: #242424;
                color: #ffffff;
                border: 2px solid #00d084;
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                min-width: 300px;
            }
            QLabel {
                color: #d4af37;
            }
            QPushButton {
                background-color: #00d084;
                color: #1a1a1a;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #00ff9a;
            }
        """)
        
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("Enter Study ID (or part of it):"))
        
        input_field = QLineEdit()
        input_field.setPlaceholderText("e.g., 10160120")
        layout.addWidget(input_field)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        load_btn = QPushButton("Load All Series")
        def on_load():
            study_id = input_field.text().strip()
            if not study_id:
                QMessageBox.warning(dialog, "Empty Input", "Please enter a Study ID")
                return
            
            # Find all series with matching Study ID
            matching_vols = []
            for vol_id, vol_info in self.volumes.items():
                vol_study_id = str(vol_info.get('StudyID', ''))
                if study_id.lower() in vol_study_id.lower():
                    matching_vols.append(vol_id)
            
            if not matching_vols:
                QMessageBox.information(dialog, "No Results", f"No studies found with ID containing '{study_id}'")
                return
            
            # Load all matching series
            print(f"📚 Loading {len(matching_vols)} series from study ID: {study_id}")
            for vol_id in matching_vols:
                self.load_study_clicked_signal.emit(vol_id)
            
            dialog.accept()
            QMessageBox.information(dialog, "Success", f"Loaded {len(matching_vols)} series from study ID: {study_id}")
        
        load_btn.clicked.connect(on_load)
        btn_layout.addWidget(load_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.exec()
