"""
Volume Management Panel - Display and manage loaded 3D volumes
3D Slicer-style DICOM database interface with Patients/Studies/Series tabs
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QTableWidget, 
    QTableWidgetItem, QPushButton, QTabWidget, QHeaderView, QAbstractItemView, QFileDialog
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor
from datetime import datetime
import os


class VolumesPanel(QFrame):
    """Panel to display and manage loaded volumes - 3D Slicer style"""
    
    volume_selected = Signal(dict)  # Emits volume info when selected
    volume_removed = Signal(str)     # Emits volume ID when removed
    study_load_requested = Signal(str)  # Emits a folder path to request loading a study
    
    def __init__(self):
        super().__init__()
        self.volumes = {}  # Dict of volume_id: volume_info
        self.init_ui()
    
    def init_ui(self):
        """Initialize volumes panel UI - 3D Slicer style"""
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
        
        # Tab widget for Patients / Studies / Series
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #2d2d2d;
                background-color: #242424;
            }
            QTabBar::tab {
                background-color: #242424;
                color: #888;
                padding: 8px 20px;
                border: 1px solid #2d2d2d;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #1a1a1a;
                color: #00d084;
                border: 1px solid #00a860;
            }
            QTabBar::tab:hover {
                background-color: #2d2d2d;
            }
        """)
        
        # Create tab pages
        self.patients_table = self._create_patients_tab()
        self.studies_table = self._create_studies_tab()
        self.series_table = self._create_series_tab()
        
        self.tabs.addTab(self.patients_table, "👤 Patients")
        self.tabs.addTab(self.studies_table, "📋 Studies")
        self.tabs.addTab(self.series_table, "🎬 Series")
        
        layout.addWidget(self.tabs)
        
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
    
    def _create_table_style(self):
        """Create common table stylesheet"""
        return """
            QTableWidget {
                background-color: #242424;
                gridline-color: #2d2d2d;
                border: 1px solid #2d2d2d;
                border-radius: 4px;
            }
            QTableWidget::item {
                padding: 4px;
                color: #00d084;
                font-family: Menlo;
                font-size: 10px;
            }
            QTableWidget::item:selected {
                background-color: #00a860;
                color: #1a1a1a;
            }
            QHeaderView::section {
                background-color: #1a1a1a;
                color: #d4af37;
                padding: 6px;
                border: 1px solid #2d2d2d;
                font-weight: bold;
                font-family: Menlo;
                font-size: 10px;
            }
        """
    
    def _create_patients_tab(self):
        """Create patients table"""
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Patient Name", "Patient ID", "Birth Date", "Studies"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setStyleSheet(self._create_table_style())
        table.setMinimumHeight(200)
        return table
    
    def _create_studies_tab(self):
        """Create studies table"""
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Patient Name", "Study Date", "Modality", "Studies Count", "Last Study Date"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setStyleSheet(self._create_table_style())
        table.setMinimumHeight(200)
        return table
    
    def _create_series_tab(self):
        """Create series table"""
        table = QTableWidget()
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels([
            "Patient Name", "Modality", "Series Desc", "Series Date", 
            "Size (Y×X)", "Slices", "Volume ID"
        ])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setStyleSheet(self._create_table_style())
        table.setMinimumHeight(200)
        table.itemSelectionChanged.connect(self.on_series_selected)
        return table
    
    def add_volume(self, volume_id, volume_info):
        """Add a loaded volume to the panel"""
        self.volumes[volume_id] = volume_info
        self.refresh_tables()
    
    def refresh_tables(self):
        """Refresh all three tables"""
        # Clear existing rows
        self.patients_table.setRowCount(0)
        self.studies_table.setRowCount(0)
        self.series_table.setRowCount(0)
        
        if not self.volumes:
            return
        
        # Organize data by patient
        patients_dict = {}
        for vol_id, vol_info in self.volumes.items():
            patient_name = vol_info.get('PatientName', 'Unknown')
            if patient_name not in patients_dict:
                patients_dict[patient_name] = {
                    'PatientID': vol_info.get('PatientID', 'N/A'),
                    'BirthDate': vol_info.get('BirthDate', ''),
                    'volumes': []
                }
            patients_dict[patient_name]['volumes'].append((vol_id, vol_info))
        
        # Populate Patients tab
        self._populate_patients_table(patients_dict)
        
        # Populate Studies tab
        self._populate_studies_table(patients_dict)
        
        # Populate Series tab
        self._populate_series_table()
    
    def _populate_patients_table(self, patients_dict):
        """Populate patients table"""
        row = 0
        for patient_name, patient_data in sorted(patients_dict.items()):
            self.patients_table.insertRow(row)
            
            # Patient name
            name_item = QTableWidgetItem(f"👤 {patient_name}")
            name_item.setForeground(QColor("#d4af37"))
            name_item.setFont(QFont("Menlo", 10, QFont.Bold))
            self.patients_table.setItem(row, 0, name_item)
            
            # Patient ID
            id_item = QTableWidgetItem(patient_data['PatientID'])
            id_item.setForeground(QColor("#00d084"))
            self.patients_table.setItem(row, 1, id_item)
            
            # Birth Date
            birth_date = patient_data.get('BirthDate', '')
            date_item = QTableWidgetItem(birth_date)
            date_item.setForeground(QColor("#888"))
            self.patients_table.setItem(row, 2, date_item)
            
            # Studies count
            studies_count = len(patient_data['volumes'])
            studies_item = QTableWidgetItem(str(studies_count))
            studies_item.setForeground(QColor("#00d084"))
            self.patients_table.setItem(row, 3, studies_item)
            
            row += 1
    
    def _populate_studies_table(self, patients_dict):
        """Populate studies table"""
        row = 0
        for patient_name, patient_data in sorted(patients_dict.items()):
            # For each patient, add one row
            self.studies_table.insertRow(row)
            
            # Patient name
            name_item = QTableWidgetItem(f"👤 {patient_name}")
            name_item.setForeground(QColor("#d4af37"))
            name_item.setFont(QFont("Menlo", 10, QFont.Bold))
            self.studies_table.setItem(row, 0, name_item)
            
            # Get study date from first volume
            volumes = patient_data['volumes']
            if volumes:
                first_vol = volumes[0][1]
                study_date = first_vol.get('StudyDate', '')
                modalities = set()
                latest_date = study_date
                
                for vol_id, vol_info in volumes:
                    mod = vol_info.get('Modality', 'Unknown')
                    modalities.add(mod)
                    vol_date = vol_info.get('StudyDate', '')
                    if vol_date > latest_date:
                        latest_date = vol_date
            else:
                study_date = ''
                modalities = set()
                latest_date = ''
            
            # Study Date
            date_item = QTableWidgetItem(study_date)
            date_item.setForeground(QColor("#888"))
            self.studies_table.setItem(row, 1, date_item)
            
            # Modalities
            mod_str = ', '.join(sorted(modalities)) if modalities else 'N/A'
            mod_item = QTableWidgetItem(mod_str)
            mod_item.setForeground(QColor("#00d084"))
            self.studies_table.setItem(row, 2, mod_item)
            
            # Studies count
            count_item = QTableWidgetItem(str(len(volumes)))
            count_item.setForeground(QColor("#00d084"))
            self.studies_table.setItem(row, 3, count_item)
            
            # Last Study Date
            last_date_item = QTableWidgetItem(latest_date)
            last_date_item.setForeground(QColor("#888"))
            self.studies_table.setItem(row, 4, last_date_item)
            
            row += 1
    
    def _populate_series_table(self):
        """Populate series table"""
        row = 0
        for vol_id, vol_info in sorted(self.volumes.items(), 
                                       key=lambda x: x[1].get('PatientName', '')):
            self.series_table.insertRow(row)
            
            # Patient name
            patient_name = vol_info.get('PatientName', 'Unknown')
            name_item = QTableWidgetItem(f"👤 {patient_name}")
            name_item.setForeground(QColor("#d4af37"))
            self.series_table.setItem(row, 0, name_item)
            
            # Modality
            modality = vol_info.get('Modality', 'Unknown')
            mod_item = QTableWidgetItem(f"🎬 {modality}")
            mod_item.setForeground(QColor("#00d084"))
            self.series_table.setItem(row, 1, mod_item)
            
            # Series Description
            series_desc = vol_info.get('SeriesDescription', 'Series')
            desc_item = QTableWidgetItem(series_desc[:40])
            desc_item.setForeground(QColor("#888"))
            self.series_table.setItem(row, 2, desc_item)
            
            # Series Date
            series_date = vol_info.get('SeriesDate', '')
            date_item = QTableWidgetItem(series_date)
            date_item.setForeground(QColor("#888"))
            self.series_table.setItem(row, 3, date_item)
            
            # Volume Size (Y×X)
            volume_shape = vol_info.get('VolumeShape', (0, 0, 0))
            if len(volume_shape) >= 3:
                size_str = f"{volume_shape[1]}×{volume_shape[2]}"
            else:
                size_str = "N/A"
            size_item = QTableWidgetItem(size_str)
            size_item.setForeground(QColor("#888"))
            self.series_table.setItem(row, 4, size_item)
            
            # Number of slices
            num_slices = vol_info.get('NumSlices', 0)
            slices_item = QTableWidgetItem(str(num_slices))
            slices_item.setForeground(QColor("#00d084"))
            self.series_table.setItem(row, 5, slices_item)
            
            # Volume ID (store as data)
            vol_id_item = QTableWidgetItem(vol_id[:12])  # Show first 12 chars
            vol_id_item.setForeground(QColor("#666"))
            vol_id_item.setData(Qt.UserRole, vol_id)
            self.series_table.setItem(row, 6, vol_id_item)
            
            row += 1
    
    def on_series_selected(self):
        """Handle series selection"""
        selected_rows = self.series_table.selectedIndexes()
        if selected_rows:
            row = selected_rows[0].row()
            vol_id_item = self.series_table.item(row, 6)
            if vol_id_item:
                vol_id = vol_id_item.data(Qt.UserRole)
                if vol_id and vol_id in self.volumes:
                    vol_info = self.volumes[vol_id]
                    self.volume_selected.emit(vol_info)
    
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
        """Delete selected row(s) from the active tab"""
        # Get current tab
        current_tab = self.tabs.currentWidget()
        
        # Handle Series tab
        if current_tab == self.series_table:
            selected_rows = self.series_table.selectedIndexes()
            if selected_rows:
                row = selected_rows[0].row()
                vol_id_item = self.series_table.item(row, 6)
                if vol_id_item:
                    vol_id = vol_id_item.data(Qt.UserRole)
                    if vol_id and vol_id in self.volumes:
                        del self.volumes[vol_id]
                        self.volume_removed.emit(vol_id)
                        self.refresh_tables()
        
        # Handle Patients tab
        elif current_tab == self.patients_table:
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
        
        # Handle Studies tab
        elif current_tab == self.studies_table:
            selected_rows = self.studies_table.selectedIndexes()
            if selected_rows:
                row = selected_rows[0].row()
                patient_item = self.studies_table.item(row, 0)
                if patient_item:
                    patient_name = patient_item.text().replace("👤 ", "").strip()
                    # Remove all volumes for this patient (same as patients tab)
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
        """Open a folder selector and emit a study load request"""
        try:
            folder = QFileDialog.getExistingDirectory(self, "Select Study Folder", os.path.expanduser("~"))
            if folder:
                # Emit signal for LibraryPage (or parent) to handle discovery/loading
                self.study_load_requested.emit(folder)
        except Exception:
            # Fail silently - UI will not crash from dialog errors
            pass
