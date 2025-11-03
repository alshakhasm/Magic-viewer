"""
Library/Loading Page UI for Magic Viewer
Browse files, select series, view metadata, and load DICOM files
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QFrame,
    QLabel,
    QPushButton,
    QTreeWidgetItem,
    QTextEdit,
    QLineEdit,
    QComboBox,
    QMessageBox,
    QFileDialog,
)
from PySide6.QtCore import Qt, Signal, QSize, QTimer
from PySide6.QtGui import QIcon, QFont, QColor
import os
from pathlib import Path
from datetime import datetime
from magic_viewer.spec_kit_integration import SpecKitTheme
from magic_viewer.library_browser import LibraryBrowser
from magic_viewer.loader import FileLoader
from magic_viewer.volume_loader import VolumeLoader
from magic_viewer.volumes_panel import VolumesPanel
from magic_viewer.library_persistence import LibraryPersistence
from magic_viewer.series_discovery import SeriesDiscovery
from magic_viewer.widgets import ClearableTreeWidget


class LibraryPage(QWidget):
    """Professional library browser and file loader UI"""

    # Signals
    file_selected = Signal(str)  # Emits file path
    series_loaded = Signal(dict)  # Emits file info dict

    def __init__(self):
        super().__init__()
        # Store title as attribute
        self.window_title = "Magic Viewer - Library Browser"

        # Enable drag and drop
        self.setAcceptDrops(True)

        # Initialize library browser
        self.library = LibraryBrowser(os.path.expanduser("~/Documents"))
        self.current_file = None
        self.current_metadata = {}
        
        # Track loaded volumes
        self.loaded_volumes = {}  # Dict of volume_id: volume_info
        self.volumes_panel = VolumesPanel()  # Initialize volumes panel

        # Apply theme
        self.setStyleSheet(SpecKitTheme.get_stylesheet())

        # Build UI FIRST (so status_text exists)
        self.init_ui()
        
        # Load saved library state AFTER UI is built
        self.load_saved_volumes()

    def init_ui(self):
        """Initialize user interface"""
        # Main layout - set directly on self since this is now a QWidget
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Left panel: File browser (600px)
        left_panel = self._create_left_panel()
        left_panel.setMinimumWidth(600)
        left_panel.setMaximumWidth(800)

        # Right panel: Metadata and preview (remaining space)
        right_panel = self._create_right_panel()

        # Add to main splitter
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)

        main_layout.addWidget(splitter)
        
        # Connect signal for when volumes are loaded
        self.series_loaded.connect(self.on_volume_loaded)
        
        # Connect signal for when volumes are removed
        self.volumes_panel.volume_removed.connect(self.on_volume_removed)
        # Connect request from volumes panel to load a study (folder)
        try:
            self.volumes_panel.study_load_requested.connect(self.load_study_to_viewer)
        except Exception:
            # If volumes_panel doesn't implement the signal for some reason, ignore
            pass
        # Connect Load Study button click (load selected study from library to viewer)
        try:
            self.volumes_panel.load_study_clicked_signal.connect(self.load_selected_study_to_viewer)
        except Exception:
            pass
        # Connect request to load study directly to viewer
        try:
            self.volumes_panel.study_load_to_viewer.connect(self.on_study_load_to_viewer)
        except Exception:
            pass

    def _create_left_panel(self):
        """Create left panel with file browser and controls"""
        panel = QFrame()
        panel.setStyleSheet(f"QFrame {{ background-color: #242424; border-right: 2px solid #d4af37; }}")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # Header: Browse button
        header_layout = QHBoxLayout()
        
        browse_btn = QPushButton("📁 Browse Folder")
        browse_btn.setMinimumHeight(36)
        browse_btn.clicked.connect(self.browse_folder)
        header_layout.addWidget(browse_btn)

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setMinimumHeight(36)
        refresh_btn.setMaximumWidth(100)
        refresh_btn.clicked.connect(self.refresh_library)
        header_layout.addWidget(refresh_btn)

        layout.addLayout(header_layout)

        # Search box
        search_label = QLabel("🔍 Search Files:")
        search_label.setFont(QFont("Menlo", 10, QFont.Bold))
        search_label.setStyleSheet("color: #d4af37;")
        layout.addWidget(search_label)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Type filename...")
        self.search_box.setMinimumHeight(32)
        self.search_box.setStyleSheet("""
            QLineEdit {
                background-color: #1a1a1a;
                color: #00d084;
                border: 1px solid #00d084;
                border-radius: 4px;
                padding: 6px;
                font-family: Menlo;
                font-size: 11px;
            }
            QLineEdit:focus {
                border: 2px solid #d4af37;
            }
        """)
        self.search_box.textChanged.connect(self.filter_files)
        layout.addWidget(self.search_box)

        # Filter dropdown
        filter_label = QLabel("📊 Filter by Type:")
        filter_label.setFont(QFont("Menlo", 10, QFont.Bold))
        filter_label.setStyleSheet("color: #d4af37;")
        layout.addWidget(filter_label)

        self.filter_combo = QComboBox()
        self.filter_combo.setMinimumHeight(32)
        self.filter_combo.addItems(["All Files", "DICOM (.dcm)", "NRRD (.nrrd)", "NIfTI (.nii)", "STL/VTK (.stl)"])
        self.filter_combo.setStyleSheet("""
            QComboBox {
                background-color: #1a1a1a;
                color: #00d084;
                border: 1px solid #00d084;
                border-radius: 4px;
                padding: 6px;
                font-family: Menlo;
                font-size: 11px;
            }
        """)
        self.filter_combo.currentTextChanged.connect(self.filter_files)
        layout.addWidget(self.filter_combo)

        # File tree
        tree_label = QLabel("📂 File Tree:")
        tree_label.setFont(QFont("Menlo", 10, QFont.Bold))
        tree_label.setStyleSheet("color: #d4af37;")
        layout.addWidget(tree_label)

        self.file_tree = ClearableTreeWidget()
        self.file_tree.setHeaderLabels(["Name", "Type", "Size"])
        self.file_tree.setColumnCount(3)
        self.file_tree.setColumnWidth(0, 300)
        self.file_tree.setColumnWidth(1, 100)
        self.file_tree.setColumnWidth(2, 100)
        self.file_tree.setStyleSheet("""
            QTreeWidget {
                background-color: #1a1a1a;
                color: #00d084;
                border: 1px solid #00a860;
                border-radius: 4px;
                gridline-color: #2d2d2d;
                font-family: Menlo;
                font-size: 10px;
            }
            QTreeWidget::item:selected {
                background-color: #00a860;
                color: #1a1a1a;
            }
            QHeaderView::section {
                background-color: #242424;
                color: #d4af37;
                padding: 4px;
                border: 1px solid #2d2d2d;
                font-weight: bold;
            }
        """)
        self.file_tree.itemSelectionChanged.connect(self.on_file_selected)
        layout.addWidget(self.file_tree)

        # Recent files label
        recent_label = QLabel("⏰ Recent Files:")
        recent_label.setFont(QFont("Menlo", 10, QFont.Bold))
        recent_label.setStyleSheet("color: #d4af37;")
        layout.addWidget(recent_label)

        # Recent files list
        self.recent_list = ClearableTreeWidget()
        self.recent_list.setHeaderLabels(["File", "Modified"])
        self.recent_list.setColumnCount(2)
        self.recent_list.setMaximumHeight(150)
        self.recent_list.setStyleSheet("""
            QTreeWidget {
                background-color: #1a1a1a;
                color: #00d084;
                border: 1px solid #00a860;
                border-radius: 4px;
                font-family: Menlo;
                font-size: 9px;
            }
            QTreeWidget::item:selected {
                background-color: #00a860;
                color: #1a1a1a;
            }
            QHeaderView::section {
                background-color: #242424;
                color: #d4af37;
                padding: 4px;
                border: 1px solid #2d2d2d;
                font-weight: bold;
                font-size: 9px;
            }
        """)
        self.recent_list.itemSelectionChanged.connect(self.on_recent_selected)
        layout.addWidget(self.recent_list)

        layout.addStretch()

        return panel

    def _create_right_panel(self):
        """Create right panel with metadata, actions, and volumes list"""
        panel = QFrame()
        panel.setStyleSheet(f"QFrame {{ background-color: #1a1a1a; }}")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # ===== TOP SECTION: File Information & Actions =====
        metadata_section = QFrame()
        metadata_layout = QVBoxLayout(metadata_section)
        metadata_layout.setContentsMargins(0, 0, 0, 0)
        metadata_layout.setSpacing(12)

        # Title
        title = QLabel("📋 File Information")
        title.setFont(QFont("Menlo", 14, QFont.Bold))
        title.setStyleSheet("color: #d4af37;")
        metadata_layout.addWidget(title)

        # File path display
        path_label = QLabel("File Path:")
        path_label.setFont(QFont("Menlo", 10, QFont.Bold))
        path_label.setStyleSheet("color: #00d084;")
        metadata_layout.addWidget(path_label)

        self.path_display = QLineEdit()
        self.path_display.setReadOnly(True)
        self.path_display.setMinimumHeight(32)
        self.path_display.setStyleSheet("""
            QLineEdit {
                background-color: #242424;
                color: #00d084;
                border: 1px solid #2d2d2d;
                border-radius: 4px;
                padding: 6px;
                font-family: Menlo;
                font-size: 9px;
            }
        """)
        metadata_layout.addWidget(self.path_display)

        # Metadata display
        metadata_label = QLabel("📊 Metadata:")
        metadata_label.setFont(QFont("Menlo", 10, QFont.Bold))
        metadata_label.setStyleSheet("color: #d4af37;")
        metadata_layout.addWidget(metadata_label)

        self.metadata_text = QTextEdit()
        self.metadata_text.setReadOnly(True)
        self.metadata_text.setMaximumHeight(150)
        self.metadata_text.setStyleSheet("""
            QTextEdit {
                background-color: #242424;
                color: #00d084;
                border: 1px solid #2d2d2d;
                border-radius: 4px;
                padding: 8px;
                font-family: Menlo;
                font-size: 9px;
            }
        """)
        metadata_layout.addWidget(self.metadata_text)

        # Action buttons
        action_label = QLabel("⚡ Actions:")
        action_label.setFont(QFont("Menlo", 10, QFont.Bold))
        action_label.setStyleSheet("color: #d4af37;")
        metadata_layout.addWidget(action_label)

        button_layout = QVBoxLayout()
        button_layout.setSpacing(8)

        # Step 1: Add to Library
        add_btn = QPushButton("📂 Add Folder to Library")
        add_btn.setMinimumHeight(36)
        add_btn.setFont(QFont("Menlo", 10, QFont.Bold))
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #d4af37;
                color: #1a1a1a;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e5c158;
            }
            QPushButton:pressed {
                background-color: #c9a030;
            }
        """)
        add_btn.clicked.connect(self.browse_folder)
        button_layout.addWidget(add_btn)

        # Step 2: Load to Workspace
        load_btn = QPushButton("▶️  Load to Workspace")
        load_btn.setMinimumHeight(36)
        load_btn.setFont(QFont("Menlo", 10, QFont.Bold))
        load_btn.setStyleSheet("""
            QPushButton {
                background-color: #00d084;
                color: #1a1a1a;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00ff9a;
            }
            QPushButton:pressed {
                background-color: #00a860;
            }
        """)
        load_btn.clicked.connect(self.load_selected_file)
        button_layout.addWidget(load_btn)

        preview_btn = QPushButton("👁️  Preview Metadata")
        preview_btn.setMinimumHeight(32)
        preview_btn.setFont(QFont("Menlo", 9))
        preview_btn.clicked.connect(self.preview_metadata)
        button_layout.addWidget(preview_btn)

        copy_btn = QPushButton("📋 Copy Path")
        copy_btn.setMinimumHeight(32)
        copy_btn.setFont(QFont("Menlo", 9))
        copy_btn.clicked.connect(self.copy_path)
        button_layout.addWidget(copy_btn)

        metadata_layout.addLayout(button_layout)

        # Status area
        status_label = QLabel("📡 Status:")
        status_label.setFont(QFont("Menlo", 10, QFont.Bold))
        status_label.setStyleSheet("color: #d4af37;")
        metadata_layout.addWidget(status_label)

        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(80)
        self.status_text.setStyleSheet("""
            QTextEdit {
                background-color: #242424;
                color: #00ff9a;
                border: 1px solid #00a860;
                border-radius: 4px;
                padding: 8px;
                font-family: Menlo;
                font-size: 8px;
            }
        """)
        metadata_layout.addWidget(self.status_text)

        # ===== ADD SECTIONS WITH SPLITTER =====
        splitter = QSplitter(Qt.Vertical)
        splitter.setStyleSheet("QSplitter::handle { background-color: #2d2d2d; }")
        
        # Add volumes panel FIRST (at top)
        splitter.addWidget(self.volumes_panel)
        # Add metadata section SECOND (at bottom)
        splitter.addWidget(metadata_section)
        splitter.setStretchFactor(0, 1)  # Volumes panel - expandable (top)
        splitter.setStretchFactor(1, 0)  # Metadata section - compact (bottom)
        
        layout.addWidget(splitter)

        return panel

    def browse_folder(self):
        """Open folder browser and auto-discover DICOM series"""
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Folder to Browse",
            os.path.expanduser("~/Documents")
        )
        if folder:
            self.log_status(f"📂 Browsing folder: {folder}")
            self.library.root_path = folder
            self.auto_discover_series(folder)

    def load_selected_study_to_viewer(self, volume_id):
        """Load a selected study from library to the viewer workspace"""
        try:
            record = self.loaded_volumes.get(volume_id)
            if not record:
                self.log_status(f"⚠️  Volume not found in library: {volume_id}")
                return

            series_desc = record.get('SeriesDescription', 'Series')
            self.log_status(f"▶️  Loading to viewer: {series_desc}...")

            volume_payload = self._load_volume_from_record(record)
            if volume_payload is None:
                self.log_status("❌ Failed to load series data from disk")
                return

            self.series_loaded.emit(volume_payload)

        except Exception as e:
            self.log_status(f"❌ Error loading study: {str(e)}")
            print(f"Error: {e}")

    def _collect_dicom_files(self, root_path, series_uid):
        """Collect DICOM files for a given series UID within a folder."""
        if not root_path or not os.path.isdir(root_path):
            return []
        try:
            series_list = SeriesDiscovery.scan_folder_for_series(root_path)
            if not series_list:
                return []
            if series_uid:
                for series in series_list:
                    if series.get('series_uid') == series_uid:
                        return series.get('dicom_files', [])
            # Fallback: return files from first series
            return series_list[0].get('dicom_files', [])
        except Exception as e:
            print(f"⚠️  Could not collect DICOM files: {e}")
            return []

    def _load_volume_from_record(self, record):
        """Reconstruct volume payload from a persisted library record."""
        dicom_files = record.get('dicom_files') or []
        dicom_files = [f for f in dicom_files if os.path.exists(f)]
        series_path = record.get('path', '')

        try:
            if dicom_files:
                result = VolumeLoader.load_dicom_series_from_files(dicom_files)
            elif series_path and os.path.isdir(series_path):
                result = VolumeLoader.load_dicom_series(series_path)
            else:
                return None
        except Exception as e:
            print(f"⚠️  Failed to load DICOM data: {e}")
            return None

        if not result or result.get('volume') is None:
            return None

        return {
            'series_uid': record.get('SeriesInstanceUID'),
            'path': series_path,
            'dicom_files': dicom_files,
            'data': result['volume'],
            'series_info': result['series_info'],
            'type': 'volume_3d',
        }

    def load_study_to_viewer(self, folder_path):
        """Load a study folder directly to the viewer workspace (without adding to library)"""
        try:
            self.log_status(f"🔍 Scanning study folder: {folder_path}")
            
            # Discover series in the folder
            discovered_series = SeriesDiscovery.scan_folder_for_series(folder_path)
            
            if not discovered_series:
                self.log_status("⚠️  No DICOM series found in this folder")
                return
            
            self.log_status(f"� Found {len(discovered_series)} series. Loading first series to viewer...")
            
            # Load the first (or largest) series directly to viewer
            series_info = discovered_series[0]
            
            try:
                # Load this series
                volume_result = VolumeLoader.load_dicom_series_from_files(
                    series_info['dicom_files']
                )
                
                if volume_result and volume_result['volume'] is not None:
                    # Create volume info dict
                    volume_info = {
                        'series_uid': series_info['series_uid'],
                        'path': folder_path,
                        'dicom_files': series_info.get('dicom_files', []),
                        'data': volume_result['volume'],
                        'series_info': volume_result['series_info'],
                        'type': 'volume_3d',
                    }
                    
                    series_desc = series_info.get('series_description', 'Series')
                    volume_shape = volume_result['volume'].shape
                    self.log_status(f"✅ Loaded to viewer: {series_desc} - {volume_shape}")
                    
                    # Emit file_loaded signal to switch to viewer and display
                    self.series_loaded.emit(volume_info)
                else:
                    self.log_status(f"❌ Failed to load series: {series_info.get('series_description', 'Series')}")
            
            except Exception as e:
                self.log_status(f"❌ Error loading series: {str(e)[:50]}")
                print(f"Error: {e}")
                import traceback
                traceback.print_exc()
        
        except Exception as e:
            self.log_status(f"❌ Error during study load: {str(e)}")
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

    def auto_discover_series(self, folder_path):
        """
        Auto-discover and load all DICOM series in folder.
        Like 3D Slicer - automatically finds and loads all series.
        """
        try:
            self.log_status(f"🔍 Scanning for DICOM series...")
            
            # Use SeriesDiscovery to find all series
            discovered_series = SeriesDiscovery.scan_folder_for_series(folder_path)
            
            if not discovered_series:
                self.log_status("⚠️  No DICOM series found in this folder")
                self.refresh_library()
                return
            
            self.log_status(f"📊 Found {len(discovered_series)} series. Auto-loading...")
            
            # Load all series
            loaded_count = 0
            for i, series_info in enumerate(discovered_series, 1):
                try:
                    print(f"\n[{i}/{len(discovered_series)}] Loading: {series_info['series_description']}")
                    self.log_status(f"⏳ [{i}/{len(discovered_series)}] Loading: {series_info['series_description']}...")
                    
                    # Load this series
                    volume_result = VolumeLoader.load_dicom_series_from_files(
                        series_info['dicom_files']
                    )
                    
                    if volume_result and volume_result['volume'] is not None:
                        # Create volume info dict
                        volume_info = {
                            'series_uid': series_info['series_uid'],
                            'path': folder_path,
                            'data': volume_result['volume'],
                            'series_info': volume_result['series_info'],
                            'type': 'volume_3d',
                        }
                        
                        # Add to volumes panel (handles deduplication)
                        self.on_volume_loaded(volume_info)
                        
                        self.log_status(f"✅ [{i}/{len(discovered_series)}] Loaded: {series_info['series_description']} - {volume_result['volume'].shape}")
                        loaded_count += 1
                    else:
                        self.log_status(f"❌ [{i}/{len(discovered_series)}] Failed to load: {series_info['series_description']}")
                
                except Exception as e:
                    self.log_status(f"❌ Error loading series {i}: {str(e)[:50]}")
                    print(f"Error: {e}")
                    import traceback
                    traceback.print_exc()
            
            self.log_status(f"\n✅ Auto-discovery complete! Loaded {loaded_count}/{len(discovered_series)} series")
            
        except Exception as e:
            self.log_status(f"❌ Error during auto-discovery: {str(e)}")
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

    def refresh_library(self):
        """Scan and refresh file library"""
        try:
            files = self.library.scan_directory()
            self.populate_file_tree(files)
            self.populate_recent_files()
            self.log_status(f"✅ STEP 1: Found {len(files)} files. Now select a file and click 'Load to Workspace'")
        except Exception as e:
            self.log_status(f"❌ Error scanning: {str(e)}")

    def populate_file_tree(self, files):
        """Populate file tree with files"""
        self.file_tree.clear()

        # Group by folder
        folders = {}
        for file_info in files:
            folder_path = os.path.dirname(file_info['path'])
            if folder_path not in folders:
                folders[folder_path] = []
            folders[folder_path].append(file_info)

        # Add to tree
        for folder_path, folder_files in sorted(folders.items()):
            folder_name = os.path.basename(folder_path) or folder_path
            folder_item = QTreeWidgetItem([f"📁 {folder_name}"])
            folder_item.setForeground(0, QColor("#d4af37"))

            for file_info in folder_files:
                size_kb = os.path.getsize(file_info['path']) / 1024
                file_item = QTreeWidgetItem([
                    f"📄 {file_info['name']}",
                    file_info['type'],
                    f"{size_kb:.1f} KB"
                ])
                file_item.setData(0, Qt.UserRole, file_info['path'])
                folder_item.addChild(file_item)

            self.file_tree.addTopLevelItem(folder_item)
            folder_item.setExpanded(True)

        # Ensure no item is pre-selected after population
        self.file_tree.blockSignals(True)
        self.file_tree.clearSelection()
        self.file_tree.blockSignals(False)
        self._clear_file_selection_state()

    def populate_recent_files(self):
        """Populate recent files list"""
        self.recent_list.clear()
        recent = self.library.get_recent_files(limit=8)

        for file_info in recent:
            mtime = os.path.getmtime(file_info['path'])
            from datetime import datetime
            mtime_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")

            item = QTreeWidgetItem([
                f"📄 {file_info['name']}",
                mtime_str
            ])
            item.setData(0, Qt.UserRole, file_info['path'])
            self.recent_list.addTopLevelItem(item)

        self.recent_list.blockSignals(True)
        self.recent_list.clearSelection()
        self.recent_list.blockSignals(False)

    def on_file_selected(self):
        """Handle file selection from tree"""
        selected = self.file_tree.selectedItems()
        if selected:
            item = selected[0]
            file_path = item.data(0, Qt.UserRole)
            if file_path:
                self.select_file(file_path)
        else:
            # No selection - clear current file display
            self._clear_file_selection_state()

    def on_recent_selected(self):
        """Handle file selection from recent list"""
        selected = self.recent_list.selectedItems()
        if selected:
            item = selected[0]
            file_path = item.data(0, Qt.UserRole)
            if file_path:
                self.select_file(file_path)
        else:
            self._clear_file_selection_state()

    def select_file(self, file_path):
        """Select and display file information"""
        if not os.path.exists(file_path):
            self.log_status(f"❌ File not found: {file_path}")
            return

        self.current_file = file_path
        self.path_display.setText(file_path)
        self.file_selected.emit(file_path)

        # Display basic info
        file_size = os.path.getsize(file_path)
        file_ext = os.path.splitext(file_path)[1].lower()

        metadata_text = f"""
📁 Filename: {os.path.basename(file_path)}
📏 Size: {file_size / 1024 / 1024:.2f} MB
📋 Extension: {file_ext}
📅 Modified: {os.path.getmtime(file_path)}
        """

        self.metadata_text.setText(metadata_text.strip())
        self.log_status(f"✅ Selected: {os.path.basename(file_path)}")

    def _clear_file_selection_state(self):
        """Reset selection-dependent UI when no file is selected."""
        if self.current_file:
            self.log_status("ℹ️ Selection cleared.")
        self.current_file = None
        self.path_display.setText("--")
        self.metadata_text.clear()

    def filter_files(self):
        """Filter files by search or type"""
        search_text = self.search_box.text().lower()
        filter_type = self.filter_combo.currentText()

        # Simple filter implementation
        # In a real app, this would be more sophisticated
        if search_text or filter_type != "All Files":
            self.log_status(f"🔍 Filtering... (search: '{search_text}')")

    def preview_metadata(self):
        """Preview detailed metadata for current file"""
        if not self.current_file:
            self.log_status("❌ No file selected")
            return

        try:
            ext = os.path.splitext(self.current_file)[1].lower()
            metadata = f"📊 DETAILED METADATA\n\n"
            metadata += f"File: {os.path.basename(self.current_file)}\n"
            metadata += f"Path: {self.current_file}\n"
            metadata += f"Type: {ext}\n"

            if ext == ".dcm":
                # Read DICOM header info
                import pydicom
                dcm = pydicom.dcmread(self.current_file)
                metadata += f"\n--- DICOM Tags ---\n"
                if hasattr(dcm, 'PatientName'):
                    metadata += f"Patient: {dcm.PatientName}\n"
                if hasattr(dcm, 'PatientID'):
                    metadata += f"Patient ID: {dcm.PatientID}\n"
                if hasattr(dcm, 'Modality'):
                    metadata += f"Modality: {dcm.Modality}\n"
                if hasattr(dcm, 'SeriesDescription'):
                    metadata += f"Series: {dcm.SeriesDescription}\n"

            self.metadata_text.setText(metadata)
            self.log_status(f"✅ Metadata preview loaded")
        except Exception as e:
            self.log_status(f"❌ Error reading metadata: {str(e)}")

    def load_selected_file(self):
        """Load the selected file to workspace as 3D volume"""
        if not self.current_file:
            self.log_status("❌ No file selected. Please select a file from the library first.")
            return

        try:
            # Get the parent series folder
            series_folder = os.path.dirname(self.current_file)
            
            self.log_status(f"⏳ STEP 2: Loading series as 3D volume from {os.path.basename(series_folder)}...")
            
            # Load entire series as 3D volume
            result = VolumeLoader.load_dicom_series(series_folder)

            if result is not None and result['volume'] is not None:
                volume_data = result['volume']
                series_info = result['series_info']
                
                self.log_status(f"✅ STEP 2: Loaded 3D volume: {volume_data.shape} - {series_info['NumSlices']} slices")
                
                # Emit loaded data with series metadata
                self.series_loaded.emit({
                    'path': series_folder,
                    'data': volume_data,
                    'series_info': series_info,
                    'type': 'volume_3d'
                })
                
                self.log_status(f"✅ STEP 2 COMPLETE: 3D volume ready! Switching to Viewer tab...")
            else:
                self.log_status(f"❌ Failed to load series as 3D volume")
        except Exception as e:
            import traceback
            error_msg = str(e)
            self.log_status(f"❌ Error loading: {error_msg[:100]}")
            print(f"Detailed error: {traceback.format_exc()}")

    def dragEnterEvent(self, event):
        """Handle drag enter event"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.log_status("🎯 Drop DICOM files here to load")
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        """Handle drag move event"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        """Handle drop event - add folder to library"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            
            for url in event.mimeData().urls():
                file_path = url.toLocalFile()
                
                # Check if it's a directory
                if os.path.isdir(file_path):
                    # It's a directory - auto-discover DICOM series
                    self.log_status(f"📂 Dropped folder: {file_path}")
                    self.library.root_path = file_path
                    self.auto_discover_series(file_path)
                    break
                elif os.path.isfile(file_path):
                    # It's a file - check if it's a valid medical image
                    if self.is_dicom_file(file_path):
                        # Add parent folder to library and auto-discover
                        parent_dir = os.path.dirname(file_path)
                        self.log_status(f"📂 Dropped file in folder: {parent_dir}")
                        self.library.root_path = parent_dir
                        self.auto_discover_series(parent_dir)
                    else:
                        self.log_status("❌ File is not a supported medical image format")
        else:
            event.ignore()

    def is_dicom_file(self, file_path):
        """Check if file is DICOM by extension and/or magic bytes"""
        try:
            # Check by extension first
            ext = os.path.splitext(file_path)[1].lower()
            if ext in ['.dcm', '.nii', '.nrrd']:
                return True
            if ext == '.gz' and file_path.lower().endswith('.nii.gz'):
                return True

            # Defer to shared DICOM detection (handles files without Part 10 headers).
            if VolumeLoader._is_dicom(file_path):
                return True
            
            # Also accept files without extension if they're readable volumes
            # Try loading with FileLoader to detect format
            if not ext or ext in ['', '.img', '.raw']:
                try:
                    # Check file size - typical medical images are large
                    size = os.path.getsize(file_path)
                    if size > 1024:  # At least 1KB
                        return True
                except:
                    pass
                    
        except Exception as e:
            pass
        return False

    def find_dicom_file(self, directory, max_depth=2):
        """Recursively search for DICOM files"""
        try:
            # List all items
            items = []
            try:
                items = sorted(os.listdir(directory))
            except:
                return None
            
            # First pass: look for obvious DICOM files
            for item in items:
                path = os.path.join(directory, item)
                
                if os.path.isfile(path):
                    if self.is_dicom_file(path):
                        return path
            
            # Second pass: recurse into directories
            if max_depth > 0:
                for item in items:
                    path = os.path.join(directory, item)
                    if os.path.isdir(path):
                        result = self.find_dicom_file(path, max_depth - 1)
                        if result:
                            return result
        except Exception as e:
            self.log_status(f"❌ Error searching: {str(e)}")
        return None

    def populate_file_tree(self, directory):
        """Populate file tree with files from directory"""
        self.file_tree.clear()
        try:
            for item in sorted(os.listdir(directory)):
                path = os.path.join(directory, item)
                tree_item = QTreeWidgetItem()
                
                if os.path.isdir(path):
                    tree_item.setText(0, f"📁 {item}")
                elif self.is_dicom_file(path):
                    # DICOM file - use magic byte detection
                    tree_item.setText(0, f"📋 {item}")
                elif item.lower().endswith(('.nii', '.nii.gz', '.nrrd')):
                    tree_item.setText(0, f"📄 {item}")
                else:
                    tree_item.setText(0, f"❓ {item}")
                
                tree_item.setText(1, path)
                self.file_tree.addTopLevelItem(tree_item)
        except Exception as e:
            self.log_status(f"❌ Error reading directory: {str(e)}")

    def copy_path(self):
        """Copy current file path to clipboard"""
        if self.current_file:
            from PySide6.QtWidgets import QApplication
            clipboard = QApplication.clipboard()
            clipboard.setText(self.current_file)
            self.log_status(f"✅ Path copied to clipboard")
        else:
            self.log_status("❌ No file selected")

    def log_status(self, message):
        """Log status message"""
        self.status_text.append(message)
        # Keep only last 20 lines
        doc = self.status_text.document()
        if doc.blockCount() > 20:
            cursor = self.status_text.textCursor()
            cursor.movePosition(cursor.MoveOperation.Start)
            cursor.select(cursor.SelectionType.LineUnderCursor)
            cursor.removeSelectedText()

    def on_volume_loaded(self, volume_info):
        """Handle when a volume is loaded - update volumes panel and metadata display"""
        try:
            # Extract series UID for deduplication
            series_info = volume_info.get('series_info', {})
            series_uid = series_info.get('SeriesInstanceUID', None)
            
            # Use SeriesInstanceUID as unique identifier (prevents duplicates)
            if series_uid and series_uid != 'N/A':
                volume_id = f"series_{series_uid}"
            else:
                # Fallback: use timestamp if no SeriesInstanceUID
                import time
                volume_id = f"vol_{int(time.time() * 1000)}"
            
            # Check if volume already exists (deduplication)
            if volume_id in self.loaded_volumes:
                self.log_status(f"⏭️  Volume already in library (skipping duplicate): {series_info.get('SeriesDescription', 'Unknown')}")
                return
            
            # Extract series information (complete metadata)
            series_info = volume_info.get('series_info', {})
            
            # Extract available metadata fields
            patient_name = series_info.get('PatientName', 'Unknown Patient')
            patient_id = series_info.get('PatientID', 'N/A')
            modality = series_info.get('Modality', 'Unknown')
            series_desc = series_info.get('SeriesDescription', 'No description')
            series_num = series_info.get('SeriesNumber', 0)
            num_slices = series_info.get('NumSlices', 0)
            series_uid = series_info.get('SeriesInstanceUID', 'N/A')
            
            # Additional DICOM fields if available
            birth_date = series_info.get('PatientBirthDate', 'N/A')
            study_date = series_info.get('StudyDate', 'N/A')
            
            # Volume shape is (z, y, x)
            volume_data = volume_info.get('data')
            if volume_data is not None:
                z, y, x = volume_data.shape
                volume_shape = (z, y, x)
            else:
                volume_shape = (0, 0, 0)
            
            # Build volume display info dict
            # Capture file location info
            series_root = volume_info.get('path', '')
            dicom_files = volume_info.get('dicom_files', [])
            if not dicom_files:
                dicom_files = self._collect_dicom_files(series_root, series_uid)

            added_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            library_record = {
                'PatientName': patient_name,
                'PatientID': patient_id,
                'Modality': modality,
                'SeriesDescription': series_desc,
                'SeriesNumber': series_num,
                'NumSlices': num_slices,
                'VolumeShape': list(volume_shape),
                'BirthDate': birth_date,
                'StudyDate': study_date,
                'StudyInstanceUID': series_info.get('StudyInstanceUID', 'Unknown'),
                'StudyID': series_info.get('StudyID', 'Unknown'),
                'StudyDescription': series_info.get('StudyDescription', 'Unknown'),
                'SeriesInstanceUID': series_uid,
                'Spacing': volume_info.get('spacing', 'N/A'),
                'path': series_root,
                'dicom_files': dicom_files,
                'AddedOn': added_timestamp,
            }
            
            # Store complete metadata for display
            self.current_metadata = {
                'PatientName': patient_name,
                'PatientID': patient_id,
                'Modality': modality,
                'SeriesDescription': series_desc,
                'SeriesNumber': series_num,
                'SeriesInstanceUID': series_uid,
                'NumSlices': num_slices,
                'PatientBirthDate': birth_date,
                'StudyDate': study_date,
                'VolumeShape': f"{volume_shape[0]} × {volume_shape[1]} × {volume_shape[2]}",
                'Spacing': volume_info.get('spacing', 'N/A'),
                'Path': volume_info.get('path', 'N/A'),
            }
            
            # Store volume info for persistence (metadata only)
            self.loaded_volumes[volume_id] = library_record
            
            # Add to volumes panel
            self.volumes_panel.add_volume(volume_id, library_record)
            
            # Display metadata in metadata panel
            self.display_volume_metadata(self.current_metadata)
            
            # Save volumes to persistence
            self.save_volumes()
            
            self.log_status(f"✅ Volume added: {patient_name} ({modality}, {num_slices} slices)")

            # Auto-load the newly added volume into the viewer
            if volume_info.get('data') is not None:
                self.series_loaded.emit(volume_info)
            else:
                payload = self._load_volume_from_record(library_record)
                if payload is not None:
                    self.series_loaded.emit(payload)
            
        except Exception as e:
            self.log_status(f"⚠️  Volume add error: {str(e)[:80]}")
            import traceback
            print(f"Error in on_volume_loaded: {traceback.format_exc()}")

    def on_volume_removed(self, volume_id):
        """Handle when a volume is removed from library"""
        try:
            # Remove from loaded_volumes dict
            if volume_id in self.loaded_volumes:
                removed_vol = self.loaded_volumes[volume_id]
                del self.loaded_volumes[volume_id]
                
                # Get info for logging
                patient_name = removed_vol.get('PatientName', 'Unknown')
                series_desc = removed_vol.get('SeriesDescription', 'Series')
                
                # Save updated library
                self.save_volumes()
                
                self.log_status(f"🗑️  Removed: {patient_name} - {series_desc}")
            
        except Exception as e:
            self.log_status(f"❌ Error removing volume: {str(e)[:80]}")
            import traceback
            print(f"Error in on_volume_removed: {traceback.format_exc()}")

    def display_volume_metadata(self, metadata_dict):
        """Display comprehensive metadata from loaded volume"""
        try:
            # Format metadata for display
            metadata_lines = []
            
            # Key sections for organized display
            patient_section = [
                ("Patient Name", metadata_dict.get('PatientName', 'N/A')),
                ("Patient ID", metadata_dict.get('PatientID', 'N/A')),
                ("Birth Date", metadata_dict.get('BirthDate', 'N/A')),
            ]
            
            series_section = [
                ("Modality", metadata_dict.get('Modality', 'N/A')),
                ("Series Description", metadata_dict.get('SeriesDescription', 'N/A')),
                ("Series Number", metadata_dict.get('SeriesNumber', 'N/A')),
                ("Series UID", metadata_dict.get('SeriesInstanceUID', 'N/A')[:30] + "..."),
            ]
            
            volume_section = [
                ("Number of Slices", metadata_dict.get('NumSlices', 'N/A')),
                ("Volume Shape (Z×Y×X)", metadata_dict.get('VolumeShape', 'N/A')),
                ("Spacing", metadata_dict.get('Spacing', 'N/A')),
            ]
            
            dates_section = [
                ("Study Date", metadata_dict.get('StudyDate', 'N/A')),
                ("Path", metadata_dict.get('Path', 'N/A')[:60] + "..."),
            ]
            
            # Build formatted text
            metadata_lines.append("═" * 60)
            metadata_lines.append("📋 PATIENT INFORMATION")
            metadata_lines.append("─" * 60)
            for label, value in patient_section:
                metadata_lines.append(f"  {label:.<30} {value}")
            
            metadata_lines.append("")
            metadata_lines.append("═" * 60)
            metadata_lines.append("📊 SERIES INFORMATION")
            metadata_lines.append("─" * 60)
            for label, value in series_section:
                metadata_lines.append(f"  {label:.<30} {value}")
            
            metadata_lines.append("")
            metadata_lines.append("═" * 60)
            metadata_lines.append("🔷 VOLUME INFORMATION")
            metadata_lines.append("─" * 60)
            for label, value in volume_section:
                metadata_lines.append(f"  {label:.<30} {value}")
            
            metadata_lines.append("")
            metadata_lines.append("═" * 60)
            metadata_lines.append("📅 ADDITIONAL")
            metadata_lines.append("─" * 60)
            for label, value in dates_section:
                metadata_lines.append(f"  {label:.<30} {value}")
            
            metadata_lines.append("═" * 60)
            
            # Update metadata text display
            self.metadata_text.setPlainText("\n".join(metadata_lines))
            
        except Exception as e:
            self.metadata_text.setPlainText(f"Error displaying metadata: {str(e)}")
            print(f"Error in display_volume_metadata: {e}")

    def load_saved_volumes(self):
        """Load previously saved volumes from library persistence"""
        try:
            saved_volumes = LibraryPersistence.load_library_state()
            self.loaded_volumes = saved_volumes
            
            if saved_volumes:
                self.log_status(f"✅ Loaded {len(saved_volumes)} saved volumes")
                
                # Add each saved volume to the volumes panel
                for volume_id, volume_info in saved_volumes.items():
                    try:
                        # Ensure all required fields exist (for backward compatibility)
                        volume_shape = volume_info.get('VolumeShape', [0, 0, 0])
                        if isinstance(volume_shape, list):
                            volume_shape_tuple = tuple(volume_shape)
                        else:
                            volume_shape_tuple = volume_shape

                        volume_display = {
                            'PatientName': volume_info.get('PatientName', 'Unknown'),
                            'PatientID': volume_info.get('PatientID', 'N/A'),
                            'Modality': volume_info.get('Modality', 'Unknown'),
                            'SeriesDescription': volume_info.get('SeriesDescription', 'Series'),
                            'SeriesNumber': volume_info.get('SeriesNumber', 0),
                            'NumSlices': volume_info.get('NumSlices', volume_info.get('slices', 0)),
                            'VolumeShape': volume_shape_tuple,
                            'path': volume_info.get('path', ''),
                            'SeriesInstanceUID': volume_info.get('SeriesInstanceUID', 'N/A'),
                            'BirthDate': volume_info.get('BirthDate', ''),
                            'StudyDate': volume_info.get('StudyDate', ''),
                            'StudyInstanceUID': volume_info.get('StudyInstanceUID', 'Unknown'),
                            'StudyID': volume_info.get('StudyID', 'Unknown'),
                            'StudyDescription': volume_info.get('StudyDescription', 'Unknown'),
                            'dicom_files': volume_info.get('dicom_files', []),
                            'AddedOn': volume_info.get('AddedOn', ''),
                        }
                        self.volumes_panel.add_volume(volume_id, volume_display)
                    except Exception as e:
                        print(f"⚠️  Could not load volume {volume_id}: {e}")
            else:
                self.log_status("📝 No saved volumes. Add volumes by clicking 'Add Folder to Library'")
        except Exception as e:
            self.log_status(f"⚠️  Error loading saved volumes: {str(e)}")
            print(f"Error: {e}")
    
    def save_volumes(self):
        """Save current volumes to library persistence"""
        try:
            LibraryPersistence.save_library_state(self.loaded_volumes)
            self.log_status(f"✅ Library saved ({len(self.loaded_volumes)} volumes)")
        except Exception as e:
            self.log_status(f"⚠️  Error saving library: {str(e)}")

    def on_study_load_to_viewer(self, record):
        """Handle direct load to viewer from volumes panel"""
        try:
            volume_payload = self._load_volume_from_record(record)
            if volume_payload is None:
                self.log_status("❌ Unable to load series data from disk")
                return

            desc = record.get('SeriesDescription', 'Series')
            self.log_status(f"📂 Loading study to viewer workspace: {desc}")
            self.series_loaded.emit(volume_payload)
        except Exception as e:
            self.log_status(f"❌ Error loading study to viewer: {str(e)}")



if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    import sys

    app = QApplication(sys.argv)
    window = LibraryPage()
    window.show()
    sys.exit(app.exec())
