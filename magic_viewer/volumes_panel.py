"""
Volume Management Panel - Display and manage loaded 3D volumes
3D Slicer-style DICOM database interface with Patients/Studies/Series tabs
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QTableWidget, 
    QTableWidgetItem, QPushButton, QTabWidget, QHeaderView, QAbstractItemView, QFileDialog, QSplitter
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor
from datetime import datetime
import os
from pathlib import Path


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
        """Initialize volumes panel UI - 3D Slicer style with 3 columns (Patients | Studies | Series)"""
        self.setStyleSheet("""
            QFrame {
                background-color: #1a1a1a;
                border: 1px solid #2d2d2d;
                border-radius: 4px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        
        # Header
        header = QLabel("📚 DICOM Database")
        header.setFont(QFont("Menlo", 13, QFont.Bold))
        header.setStyleSheet("color: #d4af37;")
        layout.addWidget(header)
        
        # Create horizontal splitter for 3 columns
        columns_splitter = QSplitter(Qt.Horizontal)
        columns_splitter.setStyleSheet("QSplitter::handle { background-color: #2d2d2d; }")
        
        # Create 3 columns
        self.patients_table = self._create_patients_tab()
        self.studies_table = self._create_studies_tab()
        self.series_table = self._create_series_tab()
        
        # Connect patient selection to update studies column
        self.patients_table.itemSelectionChanged.connect(self.on_patient_selected)
        # Connect study selection to update series column
        self.studies_table.itemSelectionChanged.connect(self.on_study_selected)
        
        # Create column frames with headers
        patients_frame = self._create_column_frame("👤 Patient", self.patients_table)
        series_frame = self._create_column_frame("📋 Studies", self.studies_table)
        details_frame = self._create_column_frame("🎬 Series", self.series_table)
        
        # Add columns to splitter
        columns_splitter.addWidget(patients_frame)
        columns_splitter.addWidget(series_frame)
        columns_splitter.addWidget(details_frame)
        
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
                background-color: #d4af37;
                color: #1a1a1a;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #e5c158;
            }
            QPushButton:pressed {
                background-color: #c9a030;
            }
        """)
        clear_btn.clicked.connect(self.clear_all)
        control_layout.addWidget(clear_btn)
        
        # Delete selected row button
        delete_btn = QPushButton("🗑️  Remove Selected")
        delete_btn.setMinimumHeight(28)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff6b6b;
                color: #1a1a1a;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #ff8080;
            }
            QPushButton:pressed {
                background-color: #ff5252;
            }
        """)
        delete_btn.clicked.connect(self.delete_selected)
        control_layout.addWidget(delete_btn)

        # Load Study button - triggers a folder select and emits a signal
        load_study_btn = QPushButton("📂  Load Study")
        load_study_btn.setMinimumHeight(28)
        load_study_btn.setStyleSheet("""
            QPushButton {
                background-color: #00d084;
                color: #1a1a1a;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #00ff9a;
            }
            QPushButton:pressed {
                background-color: #00a860;
            }
        """)
        load_study_btn.clicked.connect(self.load_study_clicked)
        control_layout.addWidget(load_study_btn)
        
        control_layout.addStretch()
        layout.addLayout(control_layout)
    
    def _create_column_frame(self, title, table_widget):
        """Create a column frame with header and table"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #1a1a1a;
                border: 2px solid #00d084;
                border-radius: 6px;
                margin: 4px;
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
                color: #d4af37;
                background-color: #0a3a2a;
                padding: 12px;
                border-bottom: 2px solid #00d084;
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
                background-color: #242424;
                gridline-color: #1a1a1a;
                border: 1px solid #2d2d2d;
                border-radius: 4px;
                margin: 0px;
                padding: 0px;
            }
            QTableWidget::item {
                padding: 8px;
                color: #00d084;
                font-family: Menlo;
                font-size: 11px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #00a860;
                color: #1a1a1a;
            }
            QHeaderView::section {
                background-color: #1a1a1a;
                color: #d4af37;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #00d084;
                font-weight: bold;
                font-family: Menlo;
                font-size: 11px;
            }
            QTableWidget::verticalHeader {
                background-color: #1a1a1a;
                color: #666;
                width: 30px;
            }
        """
    
    def _create_patients_tab(self):
        """Create patients table"""
        table = QTableWidget()
        table.setColumnCount(1)
        table.setHorizontalHeaderLabels(["Patient Name"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setStyleSheet(self._create_table_style())
        table.setMinimumHeight(250)
        table.setRowHeight(0, 35)
        return table
    
    def _create_studies_tab(self):
        """Create studies table"""
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Study Date", "Study ID", "Study Description", "Series", "Date Added"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setStyleSheet(self._create_table_style())
        table.setMinimumHeight(250)
        table.setRowHeight(0, 35)
        return table
    
    def _create_series_tab(self):
        """Create series details table"""
        table = QTableWidget()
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
        table.setRowHeight(0, 35)
        return table
    
    def add_volume(self, volume_id, volume_info):
        """Add a loaded volume to the panel"""
        self.volumes[volume_id] = volume_info
        self.refresh_tables()
    
    def refresh_tables(self):
        """Refresh all three tables with hierarchical display"""
        # Clear existing rows
        self.patients_table.setRowCount(0)
        self.studies_table.setRowCount(0)
        self.series_table.setRowCount(0)
        
        if not self.volumes:
            return
        
        # Populate Patients column (always all patients)
        self._populate_patients_table()
        
        # Auto-select first patient if any exist
        if self.patients_table.rowCount() > 0:
            self.patients_table.selectRow(0)
            self.on_patient_selected()
            
            # Auto-select first study if any exist
            if self.studies_table.rowCount() > 0:
                self.studies_table.selectRow(0)
                self.on_study_selected()
    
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
            name_item.setForeground(QColor("#d4af37"))
            name_item.setFont(QFont("Menlo", 11, QFont.Bold))
            self.patients_table.setItem(row, 0, name_item)
            
            row += 1
    
    def on_patient_selected(self):
        """Handle patient selection - populate studies column"""
        self.studies_table.setRowCount(0)
        self.series_table.setRowCount(0)
        
        # Get selected patient
        selected_rows = self.patients_table.selectedIndexes()
        if not selected_rows:
            return
        
        row = selected_rows[0].row()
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
        
        # Populate studies for this patient
        row = 0
        for vol_id, vol_info in sorted(patient_volumes, key=lambda x: x[1].get('StudyDate', '')):
            self.studies_table.insertRow(row)
            
            # Study Date (Column 0)
            study_date = vol_info.get('StudyDate', '')
            date_item = QTableWidgetItem(study_date)
            date_item.setForeground(QColor("#00d084"))
            self.studies_table.setItem(row, 0, date_item)
            
            # Study ID (Column 1) - using SeriesInstanceUID
            series_uid = vol_info.get('SeriesInstanceUID', '')
            if series_uid:
                study_id = series_uid[-5:]  # Last 5 chars for brevity
            else:
                study_id = vol_id[:5]
            id_item = QTableWidgetItem(study_id)
            id_item.setForeground(QColor("#d4af37"))
            self.studies_table.setItem(row, 1, id_item)
            
            # Study Description (Column 2)
            series_desc = vol_info.get('SeriesDescription', 'Series')
            desc_item = QTableWidgetItem(series_desc)
            desc_item.setForeground(QColor("#00d084"))
            self.studies_table.setItem(row, 2, desc_item)
            
            # Series count (Column 3) - just show modality for now
            modality = vol_info.get('Modality', 'Unknown')
            series_item = QTableWidgetItem(f"{modality} ({vol_info.get('NumSlices', 0)})")
            series_item.setForeground(QColor("#888"))
            self.studies_table.setItem(row, 3, series_item)
            
            # Date Added (Column 4) - could be last modified or creation date
            date_added = vol_info.get('DateAdded', '')
            if not date_added:
                from datetime import datetime
                date_added = datetime.now().strftime('%Y-...%S.%f')[:12]
            added_item = QTableWidgetItem(date_added)
            added_item.setForeground(QColor("#666"))
            self.studies_table.setItem(row, 4, added_item)
            
            # Store vol_id for later reference in UserRole
            self.studies_table.item(row, 0).setData(Qt.UserRole, vol_id)
            
            row += 1
    
    def on_study_selected(self):
        """Handle study selection - show all series in this study"""
        self.series_table.setRowCount(0)
        
        # Get selected study (volume)
        selected_rows = self.studies_table.selectedIndexes()
        if not selected_rows:
            return
        
        row = selected_rows[0].row()
        study_item = self.studies_table.item(row, 0)
        if not study_item:
            return
        
        vol_id = study_item.data(Qt.UserRole)
        if vol_id not in self.volumes:
            return
        
        vol_info = self.volumes[vol_id]
        self.selected_volume_id = vol_id
        
        # Display series information in table format
        # For now, we have one series per study, so display the volume as a series
        self.series_table.insertRow(0)
        
        # Series # (Column 0) - using SeriesNumber
        series_num = vol_info.get('SeriesNumber', 0)
        num_item = QTableWidgetItem(str(series_num))
        num_item.setForeground(QColor("#d4af37"))
        self.series_table.setItem(0, 0, num_item)
        
        # Series Description (Column 1)
        series_desc = vol_info.get('SeriesDescription', 'Series')
        desc_item = QTableWidgetItem(series_desc)
        desc_item.setForeground(QColor("#00d084"))
        self.series_table.setItem(0, 1, desc_item)
        
        # Modality (Column 2)
        modality = vol_info.get('Modality', 'Unknown')
        mod_item = QTableWidgetItem(modality)
        mod_item.setForeground(QColor("#d4af37"))
        self.series_table.setItem(0, 2, mod_item)
        
        # Size (Column 3) - image dimensions (Y×X format)
        volume_shape = vol_info.get('VolumeShape', (0, 0, 0))
        if len(volume_shape) >= 3:
            size_str = f"{volume_shape[1]}×{volume_shape[2]}"
        else:
            size_str = "N/A"
        size_item = QTableWidgetItem(size_str)
        size_item.setForeground(QColor("#888"))
        self.series_table.setItem(0, 3, size_item)
        
        # Count (Column 4) - number of slices
        num_slices = vol_info.get('NumSlices', 0)
        count_item = QTableWidgetItem(str(num_slices))
        count_item.setForeground(QColor("#888"))
        self.series_table.setItem(0, 4, count_item)
        
        # Date Added (Column 5)
        date_added = vol_info.get('DateAdded', '')
        if not date_added:
            from datetime import datetime
            date_added = datetime.now().strftime('%Y-...%S.%f')[:12]
        added_item = QTableWidgetItem(date_added)
        added_item.setForeground(QColor("#666"))
        self.series_table.setItem(0, 5, added_item)
        
        # Store vol_id for reference
        self.series_table.item(0, 0).setData(Qt.UserRole, vol_id)
    
    def on_series_selected(self):
        """Handle series selection"""
        pass  # Details are just displayed, not selectable
    
    def on_volume_selected(self):
        """Handle volume selection"""
        selected = self.tree.selectedItems()
        if selected:
            item = selected[0]
            vol_id = item.data(0, Qt.UserRole)
            
            if vol_id and vol_id in self.volumes:
                vol_info = self.volumes[vol_id]
                self.volume_selected.emit(vol_info)
    
    def delete_selected(self):
        """Delete selected row(s) from Studies column"""
        # Delete from studies table (selected series)
        selected_rows = self.studies_table.selectedIndexes()
        if selected_rows:
            row = selected_rows[0].row()
            study_item = self.studies_table.item(row, 0)
            if study_item:
                vol_id = study_item.data(Qt.UserRole)
                if vol_id and vol_id in self.volumes:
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
        """Load the currently selected study from the volumes panel to viewer"""
        try:
            # Try studies table first (direct selection)
            selected_rows = self.studies_table.selectedIndexes()
            if selected_rows:
                row = selected_rows[0].row()
                study_item = self.studies_table.item(row, 0)
                if study_item:
                    vol_id = study_item.data(Qt.UserRole)
                    if vol_id and vol_id in self.volumes:
                        self.load_study_clicked_signal.emit(vol_id)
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
