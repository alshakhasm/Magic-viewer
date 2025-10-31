"""
Professional UI Layout for Magic Viewer
Modern dark theme with Spec Kit design system
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QScrollArea, QPushButton, QLabel, QComboBox,
    QSlider, QCheckBox, QSpinBox, QFrame, QSplitter,
    QFileDialog, QMessageBox, QProgressBar, QGroupBox
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont, QIcon, QPixmap

from .spec_kit_integration import (
    SpecKitTheme, SpecKitButton, SpecKitLabel, SpecKitCard
)


class ProfessionalCard(SpecKitCard):
    """Enhanced card with more control options"""
    
    def __init__(self, title="", parent=None):
        super().__init__(title, parent)
        self.setMinimumHeight(80)


class MagicViewerUI(QMainWindow):
    """Main UI window for Magic Viewer with Spec Kit integration"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Magic Viewer")
        self.setGeometry(100, 100, 1400, 900)
        self.setup_ui()
        self.apply_theme()

    def setup_ui(self):
        """Setup main UI layout with Spec Kit components"""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        # Main horizontal layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Left Sidebar
        sidebar_widget = QWidget()
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(12, 12, 12, 12)
        sidebar_layout.setSpacing(12)

        # Header
        title = QLabel("Magic Viewer")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        sidebar_layout.addWidget(title)

        # File Operations Group
        file_group = QGroupBox("File Operations")
        file_layout = QVBoxLayout()

        load_volume_btn = self._create_button("📁 Load Volume")
        load_seg_btn = self._create_button("📦 Load Segmentation")
        load_session_btn = self._create_button("📂 Open Session")

        file_layout.addWidget(load_volume_btn)
        file_layout.addWidget(load_seg_btn)
        file_layout.addWidget(load_session_btn)
        file_group.setLayout(file_layout)
        sidebar_layout.addWidget(file_group)

        # View Presets Group
        presets_group = QGroupBox("View Presets")
        presets_layout = QVBoxLayout()

        presets = ["Bone", "Soft Tissue", "Airway (MinIP)", "X-ray (MIP)", "Edge Pop"]
        self.preset_combo = QComboBox()
        self.preset_combo.addItems(presets)
        presets_layout.addWidget(QLabel("Select Preset:"))
        presets_layout.addWidget(self.preset_combo)

        presets_group.setLayout(presets_layout)
        sidebar_layout.addWidget(presets_group)

        # Tools Group
        tools_group = QGroupBox("Tools")
        tools_layout = QVBoxLayout()

        clipping_check = QCheckBox("Enable Clipping Planes")
        slice_node_btn = self._create_button("📍 Add Slice Bookmark")
        snapshot_btn = self._create_button("📸 Take Snapshot")
        save_session_btn = self._create_button("💾 Save Session")

        tools_layout.addWidget(clipping_check)
        tools_layout.addWidget(slice_node_btn)
        tools_layout.addWidget(snapshot_btn)
        tools_layout.addWidget(save_session_btn)
        tools_group.setLayout(tools_layout)
        sidebar_layout.addWidget(tools_group)

        # Library Browser
        library_group = QGroupBox("Library")
        library_layout = QVBoxLayout()
        library_btn = self._create_button("🗂️ Browse Local Files")
        library_layout.addWidget(library_btn)
        library_group.setLayout(library_layout)
        sidebar_layout.addWidget(library_group)

        sidebar_layout.addStretch()

        # Sidebar styling
        sidebar_widget.setLayout(sidebar_layout)
        sidebar_widget.setMaximumWidth(280)

        # Main Viewer Area
        viewer_widget = QWidget()
        viewer_layout = QVBoxLayout()
        viewer_layout.setContentsMargins(12, 12, 12, 12)

        # Toolbar
        toolbar = QHBoxLayout()
        reset_view_btn = self._create_button("↺ Reset View")
        fit_all_btn = self._create_button("⊡ Fit All")
        toolbar.addWidget(reset_view_btn)
        toolbar.addWidget(fit_all_btn)
        toolbar.addStretch()
        viewer_layout.addLayout(toolbar)

        # 3D Viewer Placeholder
        viewer_canvas = QLabel("3D Volume Viewer Area\n(VTK/PyVista Canvas)")
        viewer_canvas.setAlignment(Qt.AlignCenter)
        viewer_canvas.setMinimumHeight(500)
        viewer_layout.addWidget(viewer_canvas)

        # Status bar
        status_label = QLabel("Ready")
        viewer_layout.addWidget(status_label)

        viewer_widget.setLayout(viewer_layout)

        # Add to main layout
        main_layout.addWidget(sidebar_widget, 1)
        main_layout.addWidget(viewer_widget, 3)

        main_widget.setLayout(main_layout)

    def _create_button(self, text):
        """Create a styled button"""
        btn = QPushButton(text)
        btn.setMinimumHeight(36)
        btn.setCursor(Qt.PointingHandCursor)
        return btn

    def apply_theme(self):
        """Apply Spec Kit theme"""
        self.setStyleSheet(SpecKitTheme.get_stylesheet())
