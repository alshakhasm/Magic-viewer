"""
DICOM Viewer UI Layout
Professional DICOM medical imaging viewer with slice navigation, metadata display,
and advanced viewing tools.

Features:
- Multi-plane view (Axial, Sagittal, Coronal)
- Slice navigation and synchronization
- Patient metadata display
- Window/Level adjustment
- Measurement tools
- Slice bookmarks
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
    QPushButton, QLabel, QSlider, QCheckBox, QSpinBox, QDoubleSpinBox,
    QFrame, QSplitter, QStatusBar, QTabWidget, QTreeWidget, QTreeWidgetItem,
    QFileDialog, QMessageBox, QProgressBar, QComboBox, QApplication
)
from PySide6.QtCore import Qt, Signal, QSize, QTimer
from PySide6.QtGui import QFont, QColor, QPixmap, QImage
import os
import sys
import subprocess
from pathlib import Path
import numpy as np

from magic_viewer.spec_kit_integration import (
    SpecKitTheme, SpecKitButton, SpecKitLabel, SpecKitCard
)
from magic_viewer.navigator_module import NavigatorModule


class DicomViewerUI(QWidget):
    """Professional DICOM viewer with multi-plane display"""
    
    # Signals
    load_dicom_requested = Signal(str)
    study_closed = Signal()
    slice_changed = Signal(int, str)  # slice_number, plane
    window_level_changed = Signal(int, int)  # window, level
    bookmark_added = Signal(int, str)  # slice, description
    measurement_requested = Signal(str)  # measurement_type
    
    def __init__(self):
        super().__init__()
        # Store title as attribute since QWidget doesn't have setWindowTitle like QMainWindow
        self.window_title = "🏥 Magic Viewer - DICOM Professional"
        
        # Enable drag and drop
        self.setAcceptDrops(True)
        
        # Track current layout mode
        self.current_layout = "4up"
        self.dicom_data = None  # Store loaded DICOM data
        self.current_slice = 0  # Current slice index
        self.left_panel = None
        self.center_panel = None
        self.d3_frame = None
        self.grid_frame = None  # Grid view frame
        self.bottom_splitter = None
        self.axial_frame = None
        self.sag_frame = None
        self.cor_frame = None
        
        # Canvas references for updating images
        self.d3_canvas = None
        self.axial_canvas = None
        self.sag_canvas = None
        self.cor_canvas = None
        self.grid_canvases = []  # 8 canvases for grid view
        
        # Initialize UI
        self.init_theme()
        self.create_main_layout()
        self.setup_keyboard_shortcuts()
        
        print("✅ DICOM Viewer initialized")
    
    def init_theme(self):
        """Apply Spec Kit professional dark theme"""
        stylesheet = SpecKitTheme.get_stylesheet()
        self.setStyleSheet(stylesheet)
    
    def create_main_layout(self):
        """Create main layout with multi-plane viewer and controls"""
        # Since this is now a QWidget, set layout directly on self
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # ========== LEFT PANEL: CONTROLS ==========
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(12)

        # Sidebar module infrastructure
        self.sidebar_modules = {}
        self.module_selector = QComboBox()
        self.module_selector.setStyleSheet("margin-bottom: 6px;")
        left_layout.addWidget(self.module_selector)

        self.module_stack = QWidget()
        self.module_stack_layout = QVBoxLayout(self.module_stack)
        self.module_stack_layout.setContentsMargins(0, 0, 0, 0)
        self.module_stack_layout.setSpacing(12)
        left_layout.addWidget(self.module_stack, 1)
        
        # Navigator module (subject hierarchy)
        self.navigator_module = NavigatorModule()
        navigator_widget = self.navigator_module.widget()
        self.sidebar_modules["Navigator"] = navigator_widget
        self.module_stack_layout.addWidget(navigator_widget)
        self.navigator_module.series_activated.connect(self.on_navigator_series_selected)
        self.navigator_module.clear()

        # Window/Level Adjustment module
        wl_card = SpecKitCard("🎨 Window/Level")
        wl_layout = QVBoxLayout()
        wl_layout.setSpacing(8)
        
        # Window
        window_layout = QHBoxLayout()
        window_layout.addWidget(QLabel("Window:"))
        self.window_spinbox = QSpinBox()
        self.window_spinbox.setRange(1, 4000)
        self.window_spinbox.setValue(400)
        self.window_spinbox.setSuffix(" HU")
        window_layout.addWidget(self.window_spinbox, 1)
        wl_layout.addLayout(window_layout)
        
        # Level
        level_layout = QHBoxLayout()
        level_layout.addWidget(QLabel("Level:"))
        self.level_spinbox = QSpinBox()
        self.level_spinbox.setRange(-2000, 2000)
        self.level_spinbox.setValue(40)
        self.level_spinbox.setSuffix(" HU")
        level_layout.addWidget(self.level_spinbox, 1)
        wl_layout.addLayout(level_layout)
        
        # Presets
        preset_layout = QHBoxLayout()
        preset_layout.addWidget(QLabel("Preset:"))
        self.preset_combo = QComboBox()
        self.preset_combo.addItems(["Custom", "Lung", "Bone", "Brain", "Abdomen"])
        preset_layout.addWidget(self.preset_combo, 1)
        wl_layout.addLayout(preset_layout)
        
        wl_card.layout.addLayout(wl_layout)
        self.sidebar_modules["Window / Level"] = wl_card
        self.module_stack_layout.addWidget(wl_card)

        # Tools module container
        tools_module = QWidget()
        tools_module_layout = QVBoxLayout(tools_module)
        tools_module_layout.setContentsMargins(0, 0, 0, 0)
        tools_module_layout.setSpacing(12)

        # File operations card (inside tools module)
        file_card = SpecKitCard("📂 File Operations")
        file_layout = QVBoxLayout()
        load_btn = SpecKitButton("📁 Load DICOM Series")
        load_btn.clicked.connect(self.on_load_dicom)
        file_layout.addWidget(load_btn)

        recent_btn = SpecKitButton("⏱️ Recent Files")
        file_layout.addWidget(recent_btn)

        file_card.layout.addLayout(file_layout)
        tools_module_layout.addWidget(file_card)

        # Tools Card
        tools_card = SpecKitCard("🔧 Tools")
        tools_layout = QVBoxLayout()

        bookmark_btn = SpecKitButton("📍 Add Bookmark")
        bookmark_btn.clicked.connect(self.on_add_bookmark)
        tools_layout.addWidget(bookmark_btn)

        measure_btn = SpecKitButton("📏 Measurement")
        tools_layout.addWidget(measure_btn)

        snapshot_btn = SpecKitButton("📸 Snapshot")
        tools_layout.addWidget(snapshot_btn)

        tools_card.layout.addLayout(tools_layout)
        tools_module_layout.addWidget(tools_card)

        # Export Card
        export_card = SpecKitCard("💾 Export")
        export_layout = QVBoxLayout()
        export_layout.setSpacing(6)

        export_screenshot_btn = SpecKitButton("📷 Export Screenshot")
        export_layout.addWidget(export_screenshot_btn)

        export_session_btn = SpecKitButton("🗃️ Export Session")
        export_layout.addWidget(export_session_btn)

        export_card.layout.addLayout(export_layout)
        tools_module_layout.addWidget(export_card)

        self.sidebar_modules["Tools"] = tools_module
        self.module_stack_layout.addWidget(tools_module)

        # Patient info pinned below modules
        info_card = SpecKitCard("👤 Patient Information")
        info_layout = QVBoxLayout()
        info_layout.setSpacing(6)

        self.patient_name_label = SpecKitLabel("Name: Not loaded", "small")
        self.patient_id_label = SpecKitLabel("ID: --", "small")
        self.study_date_label = SpecKitLabel("Date: --", "small")
        self.modality_label = SpecKitLabel("Modality: --", "small")
        self.series_desc_label = SpecKitLabel("Series: --", "small")

        info_layout.addWidget(self.patient_name_label)
        info_layout.addWidget(self.patient_id_label)
        info_layout.addWidget(self.study_date_label)
        info_layout.addWidget(self.modality_label)
        info_layout.addWidget(self.series_desc_label)

        info_card.layout.addLayout(info_layout)
        left_layout.addWidget(info_card)

        # Slice navigation pinned below modules
        nav_card = SpecKitCard("🎚️ Slice Navigation")
        nav_layout = QVBoxLayout()
        nav_layout.setSpacing(8)

        plane_layout = QHBoxLayout()
        plane_layout.addWidget(QLabel("Plane:"))
        self.plane_combo = QComboBox()
        self.plane_combo.addItems(["Axial", "Sagittal", "Coronal", "3D"])
        plane_layout.addWidget(self.plane_combo, 1)
        nav_layout.addLayout(plane_layout)

        nav_layout.addWidget(QLabel("Slice:"))
        self.slice_slider = QSlider(Qt.Horizontal)
        self.slice_slider.setMinimum(0)
        self.slice_slider.setMaximum(100)
        self.slice_slider.sliderMoved.connect(self.on_slice_changed)
        nav_layout.addWidget(self.slice_slider)

        slice_spin_layout = QHBoxLayout()
        slice_spin_layout.addWidget(QLabel("Slice #:"))
        self.slice_spinbox = QSpinBox()
        self.slice_spinbox.setMinimum(0)
        self.slice_spinbox.setMaximum(100)
        self.slice_spinbox.valueChanged.connect(self.on_slice_spinbox_changed)
        slice_spin_layout.addWidget(self.slice_spinbox, 1)
        nav_layout.addLayout(slice_spin_layout)

        nav_card.layout.addLayout(nav_layout)
        left_layout.addWidget(nav_card)

        # Populate module selector and show first module
        for widget in self.sidebar_modules.values():
            widget.hide()
        if self.sidebar_modules:
            module_names = list(self.sidebar_modules.keys())
            self.module_selector.addItems(module_names)
            self.module_selector.currentTextChanged.connect(self.show_sidebar_module)
            self.module_selector.setCurrentText("Navigator")
            self.show_sidebar_module("Navigator")

        left_layout.addStretch()
        
        left_panel.setLayout(left_layout)
        left_panel.setMaximumWidth(300)
        
        # ========== CENTER PANEL: VIEWER ==========
        center_panel = QWidget()
        center_layout = QVBoxLayout()
        center_layout.setContentsMargins(12, 12, 12, 12)
        center_layout.setSpacing(12)
        
        # Viewer toolbar
        toolbar_layout = QHBoxLayout()
        
        # Layout selector buttons
        layout_label = QLabel("🔘 Layout:")
        layout_label.setFont(QFont("Menlo", 11, QFont.Bold))
        layout_label.setStyleSheet("color: #d4af37;")
        toolbar_layout.addWidget(layout_label)
        
        # Layout buttons
        layout_2d = SpecKitButton("2D")
        layout_2d.clicked.connect(self.set_layout_2d)
        toolbar_layout.addWidget(layout_2d)
        
        layout_3up = SpecKitButton("3UP")
        layout_3up.clicked.connect(self.set_layout_3up)
        toolbar_layout.addWidget(layout_3up)
        
        layout_3d = SpecKitButton("3D")
        layout_3d.clicked.connect(self.set_layout_3d)
        toolbar_layout.addWidget(layout_3d)
        
        layout_4up = SpecKitButton("4UP")
        layout_4up.clicked.connect(self.set_layout_4up)
        toolbar_layout.addWidget(layout_4up)
        
        layout_grid = SpecKitButton("GRID")
        layout_grid.setStyleSheet("""
            QPushButton {
                background-color: #d4af37;
                color: #1a1a1a;
            }
            QPushButton:hover {
                background-color: #e5c158;
            }
        """)
        layout_grid.clicked.connect(self.set_layout_grid)
        toolbar_layout.addWidget(layout_grid)
        
        toolbar_layout.addSpacing(20)

        close_btn = SpecKitButton("❌ Close Study")
        close_btn.setToolTip("Close the active study and return to Library view")
        close_btn.clicked.connect(self.on_close_study)
        toolbar_layout.addWidget(close_btn)

        restart_btn = SpecKitButton("🔄 Restart")
        restart_btn.setToolTip("Restart Magic Viewer")
        restart_btn.clicked.connect(self.request_restart)
        toolbar_layout.addWidget(restart_btn)

        reset_btn = SpecKitButton("↻ Reset View")
        fit_btn = SpecKitButton("⊡ Fit All")
        zoom_in_btn = SpecKitButton("🔍+ Zoom In")
        zoom_out_btn = SpecKitButton("🔍- Zoom Out")
        
        toolbar_layout.addWidget(reset_btn)
        toolbar_layout.addWidget(fit_btn)
        toolbar_layout.addWidget(zoom_in_btn)
        toolbar_layout.addWidget(zoom_out_btn)
        toolbar_layout.addStretch()
        
        center_layout.addLayout(toolbar_layout)
        
        # Multi-plane viewer with 3D on top, slices on bottom
        # Top row: full width 3D view
        # Bottom row: 3 slice views (Axial, Sagittal, Coronal)
        
        main_splitter = QSplitter(Qt.Vertical)
        
        # TOP: 3D Volume View
        d3_frame = QFrame()
        d3_frame.setStyleSheet("QFrame { border: 1px solid #2d2d2d; }")
        d3_layout = QVBoxLayout()
        d3_label = SpecKitLabel("3D Volume Render", "small")
        d3_canvas = QLabel("3D Volume Rendering\n(VTK Canvas)")
        d3_canvas.setAlignment(Qt.AlignCenter)
        d3_layout.addWidget(d3_label)
        d3_layout.addWidget(d3_canvas, 1)
        d3_frame.setLayout(d3_layout)
        main_splitter.addWidget(d3_frame)
        self.d3_frame = d3_frame
        self.d3_canvas = d3_canvas
        
        # BOTTOM ROW: Three slice views side by side
        bottom_splitter = QSplitter(Qt.Horizontal)
        
        # Bottom-Left: Axial view
        axial_frame = QFrame()
        axial_frame.setStyleSheet("QFrame { border: 1px solid #2d2d2d; }")
        axial_layout = QVBoxLayout()
        axial_label = SpecKitLabel("Axial (Z)", "small")
        axial_canvas = QLabel("Axial Slice\n(VTK Canvas)")
        axial_canvas.setAlignment(Qt.AlignCenter)
        axial_layout.addWidget(axial_label)
        axial_layout.addWidget(axial_canvas, 1)
        axial_frame.setLayout(axial_layout)
        bottom_splitter.addWidget(axial_frame)
        self.axial_frame = axial_frame
        self.axial_canvas = axial_canvas
        
        # Bottom-Center: Sagittal view
        sag_frame = QFrame()
        sag_frame.setStyleSheet("QFrame { border: 1px solid #2d2d2d; }")
        sag_layout = QVBoxLayout()
        sag_label = SpecKitLabel("Sagittal (Y)", "small")
        sag_canvas = QLabel("Sagittal Slice\n(VTK Canvas)")
        sag_canvas.setAlignment(Qt.AlignCenter)
        sag_layout.addWidget(sag_label)
        sag_layout.addWidget(sag_canvas, 1)
        sag_frame.setLayout(sag_layout)
        bottom_splitter.addWidget(sag_frame)
        self.sag_frame = sag_frame
        self.sag_canvas = sag_canvas
        
        # Bottom-Right: Coronal view
        cor_frame = QFrame()
        cor_frame.setStyleSheet("QFrame { border: 1px solid #2d2d2d; }")
        cor_layout = QVBoxLayout()
        cor_label = SpecKitLabel("Coronal (X)", "small")
        cor_canvas = QLabel("Coronal Slice\n(VTK Canvas)")
        cor_canvas.setAlignment(Qt.AlignCenter)
        cor_layout.addWidget(cor_label)
        cor_layout.addWidget(cor_canvas, 1)
        cor_frame.setLayout(cor_layout)
        bottom_splitter.addWidget(cor_frame)
        self.cor_frame = cor_frame
        self.cor_canvas = cor_canvas
        
        bottom_splitter.setSizes([400, 400, 400])
        main_splitter.addWidget(bottom_splitter)
        main_splitter.setSizes([500, 300])
        self.bottom_splitter = bottom_splitter
        
        # GRID VIEW: 4x2 grid of sequential slices (8 slices total)
        self.grid_frame = QFrame()
        self.grid_frame.setStyleSheet("QFrame { border: 1px solid #2d2d2d; background-color: #1a1a1a; }")
        self.grid_frame.hide()  # Hidden by default
        grid_layout = QVBoxLayout()
        grid_layout.setContentsMargins(8, 8, 8, 8)
        grid_layout.setSpacing(4)
        
        # Title
        grid_title = SpecKitLabel("Sequential Grid View (8 Slices)", "small")
        grid_layout.addWidget(grid_title)
        
        # Create 4x2 grid of slice canvases
        grid_container = QWidget()
        grid_container_layout = QVBoxLayout()
        grid_container_layout.setSpacing(4)
        
        # Row 1: Slices 0-3
        row1_layout = QHBoxLayout()
        row1_layout.setSpacing(4)
        for i in range(4):
            slice_frame = QFrame()
            slice_frame.setStyleSheet("QFrame { border: 1px solid #444; background-color: #242424; }")
            slice_layout = QVBoxLayout()
            slice_layout.setContentsMargins(4, 4, 4, 4)
            slice_label = QLabel(f"Slice {i}")
            slice_label.setStyleSheet("color: #00d084; font-size: 9px; font-weight: bold;")
            slice_label.setAlignment(Qt.AlignCenter)
            slice_canvas = QLabel(f"Slice {i}")
            slice_canvas.setStyleSheet("color: #888; font-size: 8px;")
            slice_canvas.setAlignment(Qt.AlignCenter)
            slice_canvas.setMinimumSize(120, 120)
            slice_layout.addWidget(slice_label)
            slice_layout.addWidget(slice_canvas, 1)
            slice_frame.setLayout(slice_layout)
            row1_layout.addWidget(slice_frame)
            self.grid_canvases.append(slice_canvas)
        grid_container_layout.addLayout(row1_layout)
        
        # Row 2: Slices 4-7
        row2_layout = QHBoxLayout()
        row2_layout.setSpacing(4)
        for i in range(4, 8):
            slice_frame = QFrame()
            slice_frame.setStyleSheet("QFrame { border: 1px solid #444; background-color: #242424; }")
            slice_layout = QVBoxLayout()
            slice_layout.setContentsMargins(4, 4, 4, 4)
            slice_label = QLabel(f"Slice {i}")
            slice_label.setStyleSheet("color: #00d084; font-size: 9px; font-weight: bold;")
            slice_label.setAlignment(Qt.AlignCenter)
            slice_canvas = QLabel(f"Slice {i}")
            slice_canvas.setStyleSheet("color: #888; font-size: 8px;")
            slice_canvas.setAlignment(Qt.AlignCenter)
            slice_canvas.setMinimumSize(120, 120)
            slice_layout.addWidget(slice_label)
            slice_layout.addWidget(slice_canvas, 1)
            slice_frame.setLayout(slice_layout)
            row2_layout.addWidget(slice_frame)
            self.grid_canvases.append(slice_canvas)
        grid_container_layout.addLayout(row2_layout)
        
        grid_container.setLayout(grid_container_layout)
        grid_layout.addWidget(grid_container, 1)
        self.grid_frame.setLayout(grid_layout)
        
        # Add grid frame to main splitter so it can toggle visibility
        main_splitter.addWidget(self.grid_frame)
        
        splitter = main_splitter
        
        center_layout.addWidget(splitter, 1)
        
        # Image info bar
        info_bar_layout = QHBoxLayout()
        self.pixel_value_label = SpecKitLabel("Pixel: --", "small")
        self.coordinate_label = SpecKitLabel("Position: (0, 0, 0)", "small")
        self.zoom_label = SpecKitLabel("Zoom: 100%", "small")
        
        info_bar_layout.addWidget(self.pixel_value_label)
        info_bar_layout.addWidget(self.coordinate_label)
        info_bar_layout.addStretch()
        info_bar_layout.addWidget(self.zoom_label)
        
        center_layout.addLayout(info_bar_layout)
        
        center_panel.setLayout(center_layout)
        
        # ========== RIGHT PANEL: BOOKMARKS & HISTORY ==========
        # HIDDEN FOR NOW - Set to None and don't add to layout
        right_panel = None
        
        # ========== ADD ALL PANELS TO MAIN ==========
        main_layout.addWidget(left_panel, 0)
        
        # Create a container for center panel and collapse button
        center_container = QWidget()
        center_container_layout = QHBoxLayout()
        center_container_layout.setContentsMargins(0, 0, 0, 0)
        center_container_layout.setSpacing(0)
        
        # Collapse/Expand Button (right side of divider)
        collapse_btn = QPushButton("◀")  # Chevron arrow left
        collapse_btn.setMaximumWidth(30)
        collapse_btn.setMinimumHeight(40)
        collapse_btn.setToolTip("Collapse Sidebar")
        collapse_btn.setStyleSheet("""
            QPushButton {
                background-color: #00a860;
                color: #1a1a1a;
                border: 1px solid #2d2d2d;
                padding: 6px 4px;
                border-radius: 0px;
                font-weight: 600;
                font-size: 12px;
                font-family: Menlo;
            }
            QPushButton:hover {
                background-color: #00ff9a;
            }
            QPushButton:pressed {
                background-color: #00815a;
            }
        """)
        self.collapse_btn = collapse_btn
        collapse_btn.clicked.connect(lambda: self.toggle_sidebar(left_panel, collapse_btn))
        
        center_container_layout.addWidget(collapse_btn)
        center_container_layout.addWidget(center_panel, 1)
        center_container.setLayout(center_container_layout)
        
        main_layout.addWidget(center_container, 1)
        # RIGHT PANEL HIDDEN
        # main_layout.addWidget(right_panel, 0)
    
    def request_restart(self):
        """Restart the application by re-launching via run script or main app."""
        try:
            app_root = Path(__file__).resolve().parent.parent
            run_script = app_root / "run_ui.sh"
            if run_script.exists():
                cmd = ["/bin/bash", str(run_script)]
            else:
                app_path = app_root / "test_magic_viewer_app.py"
                if not app_path.exists():
                    raise FileNotFoundError(app_path)
                cmd = [sys.executable, str(app_path)]

            log_path = app_root / "restart.log"
            self.log_status(f"🔄 Restarting Magic Viewer... (log: {log_path.name})")
            with open(log_path, "w") as log_file:
                subprocess.Popen(cmd, cwd=str(app_root), stdout=log_file, stderr=log_file, start_new_session=True)

            QTimer.singleShot(300, lambda: QApplication.instance().quit())
        except Exception as e:
            print(f"❌ Restart failed: {e}")
            self.log_status(f"❌ Restart failed: {str(e)[:60]}")

    def show_sidebar_module(self, module_name):
        """Show only the selected sidebar module."""
        for name, widget in self.sidebar_modules.items():
            widget.setVisible(name == module_name)

    def on_navigator_series_selected(self, record):
        """Handle selection from navigator sidebar."""
        series_desc = record.get('SeriesDescription', 'Series')
        self.log_status(f"🧭 Navigator selected: {series_desc}")

    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts for common operations"""
        # TODO: Implement keyboard shortcuts
        pass
    
    def dragEnterEvent(self, event):
        """Handle drag enter event"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.log_status("🎯 Drop files here to load DICOM")
        else:
            event.ignore()
    
    def dragMoveEvent(self, event):
        """Handle drag move event"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()
    
    def dropEvent(self, event):
        """Handle drop event - load DICOM files"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            
            for url in event.mimeData().urls():
                file_path = url.toLocalFile()
                
                # Check if it's a file or directory
                if os.path.isfile(file_path):
                    # It's a DICOM file
                    self.load_dicom_file(file_path)
                    break  # Load only first file
                elif os.path.isdir(file_path):
                    # It's a directory - find first DICOM file
                    dicom_file = self.find_dicom_file_recursive(file_path)
                    if dicom_file:
                        self.load_dicom_file(dicom_file)
                    else:
                        self.log_status("❌ No DICOM files found in directory")
                    return
        else:
            event.ignore()
    
    def load_dicom_file(self, file_path):
        """Load a DICOM file via drag-drop"""
        self.log_status(f"⏳ Loading {os.path.basename(file_path)}...")
        try:
            from magic_viewer.loader import FileLoader
            data = FileLoader.load_volume(file_path)
            
            if data is not None:
                file_info = {
                    'path': file_path,
                    'data': data,
                    'type': 'volume'
                }
                self.on_dicom_loaded(file_info)
            else:
                self.log_status(f"❌ Failed to load file")
        except Exception as e:
            self.log_status(f"❌ Error: {str(e)}")

    def find_dicom_file_recursive(self, directory, max_depth=2):
        """Recursively search for DICOM files"""
        try:
            items = []
            try:
                items = sorted(os.listdir(directory))
            except:
                return None
            
            # Check files in current directory first
            for item in items:
                path = os.path.join(directory, item)
                if os.path.isfile(path):
                    if self._is_dicom_file(path):
                        return path
            
            # Then recurse
            if max_depth > 0:
                for item in items:
                    path = os.path.join(directory, item)
                    if os.path.isdir(path):
                        result = self.find_dicom_file_recursive(path, max_depth - 1)
                        if result:
                            return result
        except:
            pass
        return None

    def _is_dicom_file(self, file_path):
        """Check if file is DICOM"""
        try:
            ext = os.path.splitext(file_path)[1].lower()
            if ext in ['.dcm', '.nii', '.nrrd']:
                return True
            if ext == '.gz' and file_path.lower().endswith('.nii.gz'):
                return True
            
            # Check DICOM magic bytes
            try:
                with open(file_path, 'rb') as f:
                    f.seek(128)
                    magic = f.read(4)
                    if magic == b'DICM':
                        return True
            except:
                pass
            
            if not ext or ext in ['', '.img', '.raw']:
                try:
                    size = os.path.getsize(file_path)
                    if size > 1024:
                        return True
                except:
                    pass
        except:
            pass
        return False
    
    def toggle_sidebar(self, sidebar_widget, button):
        """Toggle sidebar collapse/expand"""
        is_visible = sidebar_widget.isVisible()
        sidebar_widget.setVisible(not is_visible)
        
        if is_visible:
            # Collapse sidebar
            sidebar_widget.setMaximumWidth(0)
            button.setText("▶")  # Arrow pointing right
            button.setToolTip("Expand Sidebar")
        else:
            # Expand sidebar
            sidebar_widget.setMaximumWidth(300)
            button.setText("◀")  # Arrow pointing left
            button.setToolTip("Collapse Sidebar")
    
    def on_load_dicom(self):
        """Handle DICOM file loading"""
        folder = QFileDialog.getExistingDirectory(self, "Select DICOM Folder")
        if folder:
            self.load_dicom_requested.emit(folder)
            self.update_patient_info({
                'patient_name': 'Loading...',
                'patient_id': '--',
                'study_date': '--',
                'modality': '--',
                'series_description': '--'
            })

    def on_close_study(self):
        """Close the currently loaded study and reset the viewer workspace."""
        if self.dicom_data is None:
            self.log_status("ℹ️ No study is currently loaded.")
            return

        self.dicom_data = None
        self.current_slice = 0

        # Reset slice controls
        self.slice_slider.blockSignals(True)
        self.slice_slider.setMaximum(0)
        self.slice_slider.setValue(0)
        self.slice_slider.blockSignals(False)

        self.slice_spinbox.blockSignals(True)
        self.slice_spinbox.setMaximum(0)
        self.slice_spinbox.setValue(0)
        self.slice_spinbox.blockSignals(False)

        # Restore placeholder text on canvases
        placeholders = [
            (self.d3_canvas, "3D Volume Rendering\n(VTK Canvas)"),
            (self.axial_canvas, "Axial Slice\n(VTK Canvas)"),
            (self.sag_canvas, "Sagittal Slice\n(VTK Canvas)"),
            (self.cor_canvas, "Coronal Slice\n(VTK Canvas)"),
        ]
        for canvas, text in placeholders:
            if canvas is None:
                continue
            canvas.clear()
            canvas.setText(text)

        for idx, canvas in enumerate(self.grid_canvases):
            if canvas is None:
                continue
            canvas.clear()
            canvas.setText(f"Slice {idx}")

        # Reset info labels
        self.pixel_value_label.setText("Pixel: --")
        self.coordinate_label.setText("Position: (0, 0, 0)")
        self.zoom_label.setText("Zoom: 100%")

        self.update_patient_info({
            'patient_name': 'Not loaded',
            'patient_id': '--',
            'study_date': '--',
            'modality': '--',
            'series_description': '--'
        })

        self.navigator_module.clear()
        self.study_closed.emit()
        self.log_status("📁 Closed study and cleared viewer.")

    def on_dicom_loaded(self, file_info):
        """Handle DICOM data loaded from library"""
        import numpy as np
        
        data = file_info.get('data')
        path = file_info.get('path', 'Unknown')
        
        if data is None:
            self.log_status("❌ Failed to load DICOM data")
            return
        
        # Store data for slice navigation
        self.dicom_data = data
        
        # Handle different data shapes
        if len(data.shape) == 2:
            # Single slice - expand to 3D
            self.dicom_data = np.expand_dims(data, axis=0)
        elif len(data.shape) == 3:
            # Already 3D (z, y, x)
            pass
        else:
            self.log_status(f"❌ Unsupported data shape: {data.shape}")
            return
        
        # Set slice range
        num_slices = self.dicom_data.shape[0]
        self.set_slice_range(num_slices)
        
        path_obj = Path(path)
        patient_name = path_obj.parent.name or "Unknown Patient"
        series_description = path_obj.stem or path_obj.name or "Series"
        study_date = file_info.get('study_date') or '--'
        modality_label = file_info.get('modality') or 'Medical Image'

        patient_info = {
            'patient_name': patient_name,
            'patient_id': file_info.get('patient_id', '--'),
            'study_date': study_date,
            'modality': modality_label,
            'series_description': series_description
        }
        self.update_patient_info(patient_info)

        file_info['patient_name'] = patient_name
        file_info['series_description'] = series_description
        file_info['study_date'] = study_date
        file_info['modality'] = modality_label
        file_info['num_slices'] = num_slices

        series_info = dict(file_info.get('series_info') or {})
        series_info.setdefault('SeriesDescription', series_description)
        series_info.setdefault('SeriesInstanceUID', file_info.get('series_uid'))
        series_info.setdefault('StudyInstanceUID', file_info.get('study_uid'))
        series_info.setdefault('StudyDescription', series_info.get('SeriesDescription', 'Study'))
        series_info.setdefault('StudyDate', study_date)
        series_info.setdefault('PatientName', patient_name)
        series_info.setdefault('PatientID', patient_info['patient_id'])
        series_info.setdefault('Modality', modality_label)
        series_info['NumSlices'] = num_slices
        file_info['series_info'] = series_info
        file_info.setdefault('series_uid', series_info.get('SeriesInstanceUID'))
        file_info.setdefault('study_uid', series_info.get('StudyInstanceUID'))
        
        self.navigator_module.show_loaded_series_from_file(file_info)
        
        # Render first slice in all canvases
        self.current_slice = 0
        self.render_all_slices()
        
        self.log_status(f"✅ Loaded: {os.path.basename(path)} - {num_slices} slices")
    
    def on_slice_changed(self):
        """Handle slice slider change"""
        slice_num = self.slice_slider.value()
        self.slice_spinbox.blockSignals(True)
        self.slice_spinbox.setValue(slice_num)
        self.slice_spinbox.blockSignals(False)
        
        # Update current slice and render
        self.current_slice = slice_num
        self.render_all_slices()
        
        plane = self.plane_combo.currentText()
        self.slice_changed.emit(slice_num, plane)
    
    def on_slice_spinbox_changed(self):
        """Handle slice spinbox change"""
        value = self.slice_spinbox.value()
        self.slice_slider.blockSignals(True)
        self.slice_slider.setValue(value)
        self.slice_slider.blockSignals(False)
        
        # Update current slice and render
        self.current_slice = value
        self.render_all_slices()
    
    def on_add_bookmark(self):
        """Add current slice as bookmark"""
        slice_num = self.slice_spinbox.value()
        self.bookmark_added.emit(slice_num, f"Slice {slice_num}")
        
        # Add to tree
        item = QTreeWidgetItem()
        item.setText(0, f"Slice {slice_num}")
        item.setText(1, "Now")
        self.bookmarks_tree.addTopLevelItem(item)
    
    def update_patient_info(self, info):
        """Update patient information display"""
        self.patient_name_label.setText(f"Name: {info.get('patient_name', 'Unknown')}")
        self.patient_id_label.setText(f"ID: {info.get('patient_id', '--')}")
        self.study_date_label.setText(f"Date: {info.get('study_date', '--')}")
        self.modality_label.setText(f"Modality: {info.get('modality', '--')}")
        self.series_desc_label.setText(f"Series: {info.get('series_description', '--')}")
    
    def numpy_to_qpixmap(self, array, width=400, height=400):
        """Convert numpy array to QPixmap for display"""
        from PIL import Image
        
        if array is None or len(array) == 0:
            return QPixmap()
        
        # Normalize to 0-255
        array_min = np.min(array)
        array_max = np.max(array)
        
        if array_max == array_min:
            # Flat array, show as gray
            normalized = np.full_like(array, 128, dtype=np.uint8)
        else:
            normalized = ((array - array_min) / (array_max - array_min) * 255).astype(np.uint8)
        
        # Convert to PIL Image
        image = Image.fromarray(normalized, mode='L')
        
        # Resize to fit canvas
        image = image.resize((width, height), Image.Resampling.LANCZOS)
        
        # Convert to QImage then QPixmap
        qimage = QImage(image.tobytes(), image.width, image.height, QImage.Format.Format_Grayscale8)
        return QPixmap.fromImage(qimage)
    
    def render_all_slices(self):
        """Render current slice across all canvases based on layout"""
        if self.dicom_data is None:
            return
        
        slice_idx = self.current_slice
        z, y, x = self.dicom_data.shape
        
        # Axial slice (z-plane) - xy view
        if slice_idx < z:
            axial_slice = self.dicom_data[slice_idx, :, :]
            axial_pixmap = self.numpy_to_qpixmap(axial_slice)
            self.axial_canvas.setPixmap(axial_pixmap.scaledToWidth(300, Qt.SmoothTransformation))
        
        # Sagittal slice (y-plane) - xz view
        if slice_idx < y:
            sag_slice = self.dicom_data[:, slice_idx, :]
            sag_pixmap = self.numpy_to_qpixmap(sag_slice)
            self.sag_canvas.setPixmap(sag_pixmap.scaledToWidth(300, Qt.SmoothTransformation))
        
        # Coronal slice (x-plane) - yz view
        if slice_idx < x:
            cor_slice = self.dicom_data[:, :, slice_idx]
            cor_pixmap = self.numpy_to_qpixmap(cor_slice)
            self.cor_canvas.setPixmap(cor_pixmap.scaledToWidth(300, Qt.SmoothTransformation))
        
        # Grid slices (8 sequential slices)
        for i, canvas in enumerate(self.grid_canvases):
            if i < z:
                grid_slice = self.dicom_data[i, :, :]
                grid_pixmap = self.numpy_to_qpixmap(grid_slice, width=150, height=150)
                canvas.setPixmap(grid_pixmap.scaledToWidth(120, Qt.SmoothTransformation))
    
    def set_slice_range(self, num_slices):
        """Set the range for slice navigation"""
        self.slice_slider.setMaximum(num_slices - 1)
        self.slice_spinbox.setMaximum(num_slices - 1)
    
    def log_status(self, message):
        """Log status message to status bar"""
        if hasattr(self, "status_bar") and self.status_bar:
            self.status_bar.showMessage(message, 3000)
        else:
            print(message)
    
    def set_layout_2d(self):
        """Switch to 2D layout (single slice plane)"""
        print("📐 Switching to 2D layout...")
        self.current_layout = "2d"
        
        # Hide 3D and show only one slice
        if self.d3_frame:
            self.d3_frame.hide()
        if self.grid_frame:
            self.grid_frame.hide()
        if self.bottom_splitter:
            # Show only axial, hide others
            if self.sag_frame:
                self.sag_frame.hide()
            if self.cor_frame:
                self.cor_frame.hide()
            if self.axial_frame:
                self.axial_frame.show()
        
        self.log_status("📐 Switched to 2D layout - Single plane view")
    
    def set_layout_3d(self):
        """Switch to 3D layout (volume rendering only)"""
        print("📐 Switching to 3D layout...")
        self.current_layout = "3d"
        
        # Hide slices, show only 3D
        if self.d3_frame:
            self.d3_frame.show()
        if self.grid_frame:
            self.grid_frame.hide()
        if self.bottom_splitter:
            self.bottom_splitter.hide()
        if self.axial_frame:
            self.axial_frame.hide()
        if self.sag_frame:
            self.sag_frame.hide()
        if self.cor_frame:
            self.cor_frame.hide()
        
        self.log_status("📐 Switched to 3D layout - Volume rendering")
    
    def set_layout_3up(self):
        """Switch to 3UP layout (3-plane view without 3D)"""
        print("📐 Switching to 3UP layout...")
        self.current_layout = "3up"
        
        # Hide 3D, show all 3 slices
        if self.d3_frame:
            self.d3_frame.hide()
        if self.grid_frame:
            self.grid_frame.hide()
        if self.bottom_splitter:
            self.bottom_splitter.show()
        if self.axial_frame:
            self.axial_frame.show()
        if self.sag_frame:
            self.sag_frame.show()
        if self.cor_frame:
            self.cor_frame.show()
        
        self.log_status("📐 Switched to 3UP layout - 3-plane view")
    
    def set_layout_4up(self):
        """Switch to 4UP layout (3D + 3 slices)"""
        print("📐 Switching to 4UP layout...")
        self.current_layout = "4up"
        
        # Show everything
        if self.d3_frame:
            self.d3_frame.show()
        if self.grid_frame:
            self.grid_frame.hide()
        if self.bottom_splitter:
            self.bottom_splitter.show()
        if self.axial_frame:
            self.axial_frame.show()
        if self.sag_frame:
            self.sag_frame.show()
        if self.cor_frame:
            self.cor_frame.show()
        
        self.log_status("📐 Switched to 4UP layout - 3D volume + 3 slices")

    def set_layout_grid(self):
        """Switch to GRID layout (4x2 grid of sequential slices)"""
        print("📐 Switching to GRID layout...")
        self.current_layout = "grid"
        
        # Hide 3D and slices, show grid
        if self.d3_frame:
            self.d3_frame.hide()
        if self.bottom_splitter:
            self.bottom_splitter.hide()
        if self.axial_frame:
            self.axial_frame.hide()
        if self.sag_frame:
            self.sag_frame.hide()
        if self.cor_frame:
            self.cor_frame.hide()
        if self.grid_frame:
            self.grid_frame.show()
        
        self.log_status("📐 Switched to GRID layout - 4x2 sequential slices")
