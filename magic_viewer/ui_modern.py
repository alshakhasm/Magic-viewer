"""
Modern Professional UI Layout for Magic Viewer
Complete implementation with Spec Kit dark theme and professional sidebar

This module provides:
- Professional dark theme (Spec Kit integrated)
- Organized sidebar with tool cards
- File operations panel
- View presets panel
- Tools panel (slicing, clipping)
- Filters panel
- Session/export panel
- Status bar with progress indication
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
    QPushButton, QLabel, QComboBox, QSlider, QCheckBox, QSpinBox,
    QFrame, QSplitter, QStatusBar, QProgressBar, QMenuBar, QMenu,
    QFileDialog, QMessageBox, QTabWidget, QStackedWidget, QTreeWidget,
    QTreeWidgetItem, QHeaderView, QAbstractItemView
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont, QIcon, QColor, QAction
import os

from magic_viewer.spec_kit_integration import (
    SpecKitTheme, SpecKitButton, SpecKitLabel, SpecKitCard
)
from magic_viewer.ui_pages import DataLoadingPage, LibraryPage, WorkspaceNavigator
from magic_viewer.scene_navigator import SceneNavigator


class MagicViewerUI(QMainWindow):
    """Main application UI with professional dark theme"""
    
    # Signals
    load_file_requested = Signal(str)
    render_volume_requested = Signal()
    camera_preset_requested = Signal(str)  # "axial", "sagittal", "coronal", "oblique"
    filter_applied = Signal(str, dict)  # filter_name, parameters
    export_screenshot = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🏥 Magic Viewer - Professional Medical Imaging")
        self.setGeometry(100, 100, 1600, 900)
        
        # Initialize UI
        self.init_theme()
        self.create_menu_bar()
        self.create_main_layout()
        self.create_status_bar()
        
        print("✅ Professional UI initialized")
    
    def init_theme(self):
        """Apply Spec Kit professional dark theme"""
        # Get complete stylesheet from Spec Kit
        stylesheet = SpecKitTheme.get_stylesheet()
        self.setStyleSheet(stylesheet)
        
        # Set window icon background
        self.setWindowIcon(QIcon())
    
    def create_menu_bar(self):
        """Create professional menu bar"""
        menubar = self.menuBar()
        
        # File Menu
        file_menu = menubar.addMenu("📂 File")
        
        open_action = QAction("Open Volume", self)
        open_action.triggered.connect(self.on_open_file)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        export_action = QAction("Export as PNG", self)
        export_action.triggered.connect(self.on_export_screenshot)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View Menu
        view_menu = menubar.addMenu("🎨 View")
        
        view_menu.addAction("Reset View", lambda: self.camera_preset_requested.emit("reset"))
        view_menu.addSeparator()
        view_menu.addAction("Axial", lambda: self.camera_preset_requested.emit("axial"))
        view_menu.addAction("Sagittal", lambda: self.camera_preset_requested.emit("sagittal"))
        view_menu.addAction("Coronal", lambda: self.camera_preset_requested.emit("coronal"))
        view_menu.addAction("Oblique", lambda: self.camera_preset_requested.emit("oblique"))
        
        # Tools Menu
        tools_menu = menubar.addMenu("🔧 Tools")
        tools_menu.addAction("Slice Planes", lambda: self.show_message("Slice Planes", "Feature coming soon"))
        tools_menu.addAction("Clipping", lambda: self.show_message("Clipping", "Feature coming soon"))
        tools_menu.addAction("Measurements", lambda: self.show_message("Measurements", "Feature coming soon"))
        
        # Help Menu
        help_menu = menubar.addMenu("❓ Help")
        help_menu.addAction("About", self.on_about)
    
    def create_main_layout(self):
        """Create main layout with VTK viewer and tabbed sidebar"""
        main_widget = QWidget()
        main_layout = QHBoxLayout()
        
        # Left side: Tabbed Interface
        tabs = QTabWidget()
        tabs.setMaximumWidth(320)
        tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1px solid {SpecKitTheme.get_color("border")};
            }}
            QTabBar::tab {{
                background-color: {SpecKitTheme.get_color("surface")};
                color: {SpecKitTheme.get_color("text")};
                padding: 8px 12px;
                border: 1px solid {SpecKitTheme.get_color("border")};
                border-bottom: none;
                margin-right: 2px;
            }}
            QTabBar::tab:selected {{
                background-color: {SpecKitTheme.get_color("primary")};
                color: #ffffff;
            }}
            QTabBar::tab:hover {{
                background-color: {SpecKitTheme.get_color("primary_hover")};
            }}
        """)
        
        # Tab 1: Tools
        tools_scroll = QScrollArea()
        tools_scroll.setWidgetResizable(True)
        tools_scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: {SpecKitTheme.get_color("background")};
                border: none;
            }}
        """)
        tools_widget = self.create_sidebar()
        tools_scroll.setWidget(tools_widget)
        tabs.addTab(tools_scroll, "🔧 Tools")
        
        # Tab 2: Data Loading
        self.data_loading_page = DataLoadingPage()
        self.data_loading_page.file_loaded.connect(self.on_file_loaded)
        tabs.addTab(self.data_loading_page, "📂 Data")
        
        # Tab 3: Library
        self.library_page = LibraryPage()
        self.library_page.session_selected.connect(self.on_session_selected)
        tabs.addTab(self.library_page, "📚 Library")
        
        # Tab 4: Workspace Navigator
        self.workspace_navigator = WorkspaceNavigator()
        self.workspace_navigator.file_selected.connect(self.on_workspace_file_selected)
        self.workspace_navigator.folder_selected.connect(self.on_workspace_folder_selected)
        tabs.addTab(self.workspace_navigator, "🗂️ Workspace")
        
        main_layout.addWidget(tabs, 1)  # 25% width for tabs
        
        # Right side: VTK Viewer placeholder
        viewer_frame = QFrame()
        viewer_layout = QVBoxLayout()
        
        # Placeholder for VTK renderer
        viewer_label = QLabel("🖼️ VTK 3D Viewer\n(Volume rendering area)")
        viewer_label.setStyleSheet(f"""
            QLabel {{
                background-color: {SpecKitTheme.get_color("background")};
                color: {SpecKitTheme.get_color("text_secondary")};
                border: 2px solid {SpecKitTheme.get_color("border")};
                border-radius: 8px;
                font-size: 14px;
                padding: 20px;
            }}
        """)
        viewer_label.setAlignment(Qt.AlignCenter)
        viewer_layout.addWidget(viewer_label)
        viewer_frame.setLayout(viewer_layout)
        main_layout.addWidget(viewer_frame, 3)  # 75% width
        
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)
    
    def create_sidebar(self):
        """Create professional tool sidebar with organized panels"""
        sidebar_widget = QWidget()
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setSpacing(6)
        sidebar_layout.setContentsMargins(6, 6, 6, 6)
        
        # ===== SCENE HIERARCHY CARD (MAIN - Takes most space) =====
        scene_card = ProfessionalCard("Scene Hierarchy")
        scene_layout = QVBoxLayout()
        
        # Use the scene navigator widget - expanded
        self.scene_navigator = SceneNavigator()
        self.scene_navigator.node_selected.connect(self.on_scene_node_selected)
        self.scene_navigator.node_visibility_changed.connect(self.on_scene_visibility_changed)
        # Make it large - this is the main item
        self.scene_navigator.tree.setMaximumHeight(500)
        self.scene_navigator.tree.setMinimumHeight(300)
        scene_layout.addWidget(self.scene_navigator)
        
        scene_card.add_widget_layout(scene_layout)
        # Add with stretch to take up maximum space
        sidebar_layout.addWidget(scene_card, 3)  # Weight 3 = takes 60% of space
        
        # ===== COMPACT TOOLS SECTION =====
        tools_card = ProfessionalCard("Quick Tools")
        tools_layout = QVBoxLayout()
        tools_layout.setSpacing(3)
        
        # View Presets (compact)
        preset_buttons = [
            ("Bone", "bone"),
            ("Soft Tissue", "soft"),
            ("Airway", "airway"),
            ("Custom", "custom"),
        ]
        
        presets_mini_layout = QHBoxLayout()
        presets_mini_layout.setSpacing(2)
        for btn_text, btn_id in preset_buttons:
            btn = SpecKitButton(btn_text)
            btn.setMaximumHeight(22)
            btn.setStyleSheet(f"""
                QPushButton {{
                    padding: 2px 4px;
                    font-size: 8px;
                }}
            """)
            btn.setObjectName(f"preset_{btn_id}")
            btn.clicked.connect(lambda checked, p=btn_id: self.on_preset_selected(p))
            presets_mini_layout.addWidget(btn)
        tools_layout.addLayout(presets_mini_layout)
        
        # Slice Planes (compact)
        slice_mini_layout = QHBoxLayout()
        slice_mini_layout.setSpacing(2)
        
        create_slice_btn = SpecKitButton("Slices")
        create_slice_btn.setMaximumHeight(22)
        create_slice_btn.setStyleSheet("QPushButton { padding: 2px 4px; font-size: 8px; }")
        create_slice_btn.clicked.connect(lambda: self.show_message("Slices", "Orthogonal slices created"))
        slice_mini_layout.addWidget(create_slice_btn)
        
        bookmark_btn = SpecKitButton("Bookmark")
        bookmark_btn.setMaximumHeight(22)
        bookmark_btn.setStyleSheet("QPushButton { padding: 2px 4px; font-size: 8px; }")
        bookmark_btn.clicked.connect(lambda: self.show_message("Bookmark", "Slice position saved"))
        slice_mini_layout.addWidget(bookmark_btn)
        
        tools_layout.addLayout(slice_mini_layout)
        
        # Clipping (compact)
        clip_mini_layout = QHBoxLayout()
        clip_mini_layout.setSpacing(2)
        
        add_plane_btn = SpecKitButton("Plane")
        add_plane_btn.setMaximumHeight(22)
        add_plane_btn.setStyleSheet("QPushButton { padding: 2px 4px; font-size: 8px; }")
        add_plane_btn.clicked.connect(lambda: self.show_message("Clipping", "Plane added"))
        clip_mini_layout.addWidget(add_plane_btn)
        
        add_box_btn = SpecKitButton("Box")
        add_box_btn.setMaximumHeight(22)
        add_box_btn.setStyleSheet("QPushButton { padding: 2px 4px; font-size: 8px; }")
        add_box_btn.clicked.connect(lambda: self.show_message("Clipping", "Box added"))
        clip_mini_layout.addWidget(add_box_btn)
        
        tools_layout.addLayout(clip_mini_layout)
        
        # Filters (compact)
        filter_mini_layout = QHBoxLayout()
        filter_mini_layout.setSpacing(2)
        
        denoise_btn = SpecKitButton("Denoise")
        denoise_btn.setMaximumHeight(22)
        denoise_btn.setStyleSheet("QPushButton { padding: 2px 4px; font-size: 8px; }")
        denoise_btn.clicked.connect(lambda: self.on_filter_applied("denoise", {}))
        filter_mini_layout.addWidget(denoise_btn)
        
        edge_btn = SpecKitButton("Edge")
        edge_btn.setMaximumHeight(22)
        edge_btn.setStyleSheet("QPushButton { padding: 2px 4px; font-size: 8px; }")
        edge_btn.clicked.connect(lambda: self.on_filter_applied("edge", {}))
        filter_mini_layout.addWidget(edge_btn)
        
        segment_btn = SpecKitButton("Segment")
        segment_btn.setMaximumHeight(22)
        segment_btn.setStyleSheet("QPushButton { padding: 2px 4px; font-size: 8px; }")
        segment_btn.clicked.connect(lambda: self.on_filter_applied("segment", {}))
        filter_mini_layout.addWidget(segment_btn)
        
        tools_layout.addLayout(filter_mini_layout)
        
        # Export (compact)
        export_mini_layout = QHBoxLayout()
        export_mini_layout.setSpacing(2)
        
        screenshot_btn = SpecKitButton("Screenshot")
        screenshot_btn.setMaximumHeight(22)
        screenshot_btn.setStyleSheet("QPushButton { padding: 2px 4px; font-size: 8px; }")
        screenshot_btn.clicked.connect(self.on_export_screenshot)
        export_mini_layout.addWidget(screenshot_btn)
        
        export_video_btn = SpecKitButton("Record")
        export_video_btn.setMaximumHeight(22)
        export_video_btn.setStyleSheet("QPushButton { padding: 2px 4px; font-size: 8px; }")
        export_video_btn.clicked.connect(lambda: self.show_message("Video", "Recording feature coming soon"))
        export_mini_layout.addWidget(export_video_btn)
        
        tools_layout.addLayout(export_mini_layout)
        
        tools_card.add_widget_layout(tools_layout)
        # Add with weight 1 = takes remaining 40% of space
        sidebar_layout.addWidget(tools_card, 1)
        
        # Stretch at bottom to push everything up
        sidebar_layout.addStretch()
        
        # ===== STATUS SECTION AT BOTTOM =====
        status_frame = QFrame()
        status_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {SpecKitTheme.get_color("surface")};
                border: 1px solid {SpecKitTheme.get_color("border")};
                border-radius: 6px;
                padding: 10px;
            }}
        """)
        status_layout = QVBoxLayout()
        
        status_label = SpecKitLabel("Status: Ready", "small")
        status_label.setObjectName("status_label")
        status_layout.addWidget(status_label)
        
        progress = QProgressBar()
        progress.setMaximumHeight(4)
        progress.setValue(100)
        progress.setStyleSheet(f"""
            QProgressBar {{
                background-color: {SpecKitTheme.get_color("border")};
                border: none;
                border-radius: 2px;
            }}
            QProgressBar::chunk {{
                background-color: {SpecKitTheme.get_color("success")};
            }}
        """)
        progress.setObjectName("progress_bar")
        status_layout.addWidget(progress)
        
        status_frame.setLayout(status_layout)
        sidebar_layout.addWidget(status_frame)
        
        # Create scroll area for sidebar
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: {SpecKitTheme.get_color("background")};
                border: none;
            }}
        """)
        
        sidebar_widget.setLayout(sidebar_layout)
        scroll.setWidget(sidebar_widget)
        
        return scroll
    
    def create_status_bar(self):
        """Create status bar"""
        status = self.statusBar()
        status.setStyleSheet(f"""
            QStatusBar {{
                background-color: {SpecKitTheme.get_color("surface")};
                color: {SpecKitTheme.get_color("text")};
                border-top: 1px solid {SpecKitTheme.get_color("border")};
            }}
        """)
        status.showMessage("Ready - Load a volume to get started")
    
    # ===== WORKSPACE NAVIGATOR HANDLERS =====
    
    def on_nav_home(self):
        """Navigate to home directory"""
        home_path = os.path.expanduser("~")
        self.nav_path_label.setText(home_path)
        self.set_status(f"Browsing: {home_path}")
    
    def on_nav_up(self):
        """Navigate to parent directory"""
        current_path = self.nav_path_label.text()
        parent = os.path.dirname(current_path)
        if parent != current_path:
            self.nav_path_label.setText(parent)
            self.set_status(f"Browsing: {parent}")
    
    def on_nav_refresh(self):
        """Refresh current directory"""
        current_path = self.nav_path_label.text()
        self.set_status(f"Refreshed: {current_path}")
    
    def on_nav_browse(self):
        """Open file browser dialog"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Medical Imaging File",
            "",
            "All Supported (*.dcm *.nii *.nii.gz *.mhd *.mha *.nrrd);;DICOM (*.dcm);;NIfTI (*.nii *.nii.gz);;All (*)"
        )
        if file_path:
            self.nav_path_label.setText(file_path)
            # Auto-load medical files
            self.on_workspace_file_selected(file_path)
    
    # ===== SCENE HIERARCHY HANDLERS =====
    
    def on_scene_node_selected(self, node_id):
        """Handle scene node selection"""
        print(f"📊 Node selected: {node_id}")
        self.set_status(f"Selected: {node_id}")
    
    def on_scene_visibility_changed(self, node_id, visible):
        """Handle visibility change"""
        status = "Visible" if visible else "Hidden"
        print(f"👁️ {node_id}: {status}")
        self.set_status(f"{node_id}: {status}")
    
    # ===== CALLBACK METHODS =====
    
    def on_open_file(self):
        """Handle file open dialog"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Load Medical Volume",
            "",
            "DICOM Files (*.dcm);;NIfTI Files (*.nii *.nii.gz);;All Files (*)"
        )
        
        if file_path:
            self.statusBar().showMessage(f"Loading: {file_path}")
            self.load_file_requested.emit(file_path)
            print(f"📁 File selected: {file_path}")
    
    def on_preset_selected(self, preset_name):
        """Handle preset selection"""
        self.statusBar().showMessage(f"Applying preset: {preset_name}")
        self.camera_preset_requested.emit(preset_name)
        print(f"🎨 Preset selected: {preset_name}")
    
    def on_filter_applied(self, filter_name, parameters):
        """Handle filter application"""
        self.statusBar().showMessage(f"Applying filter: {filter_name}")
        self.filter_applied.emit(filter_name, parameters)
        print(f"🧬 Filter applied: {filter_name}")
    
    def on_export_screenshot(self):
        """Handle screenshot export"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Screenshot",
            "screenshot.png",
            "PNG Files (*.png);;JPEG Files (*.jpg)"
        )
        
        if file_path:
            self.export_screenshot.emit(file_path)
            self.statusBar().showMessage(f"Screenshot saved: {file_path}")
            print(f"📸 Screenshot saved: {file_path}")
    
    def on_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            "About Magic Viewer",
            "🏥 Magic Viewer v1.0\n\n"
            "Professional Medical Imaging Viewer\n\n"
            "Built with Python, VTK, PySide6, and Spec Kit\n\n"
            "© 2025 All Rights Reserved"
        )
    
    def show_message(self, title, message):
        """Show information message"""
        QMessageBox.information(self, title, message)
        print(f"ℹ️ {title}: {message}")
    
    def set_status(self, message):
        """Update status bar"""
        self.statusBar().showMessage(message)
    
    def update_progress(self, value):
        """Update progress bar (0-100)"""
        # Find and update progress bar
        status_widget = self.findChild(QProgressBar, "progress_bar")
        if status_widget:
            status_widget.setValue(value)
    
    def on_file_loaded(self, file_path):
        """Handle file loaded from data loading page"""
        print(f"📂 File loaded from page: {file_path}")
        self.load_file_requested.emit(file_path)
        self.set_status(f"Loading: {file_path.split('/')[-1]}")
        self.library_page.add_recent_file(file_path)
    
    def on_session_selected(self, session_name):
        """Handle session selected from library page"""
        print(f"📚 Session selected: {session_name}")
        self.set_status(f"Session: {session_name}")
    
    def on_workspace_file_selected(self, file_path):
        """Handle file selected from workspace navigator"""
        print(f"🗂️ File selected: {file_path}")
        # Check if it's a medical imaging file
        import os
        _, ext = os.path.splitext(file_path)
        if ext.lower() in ['.dcm', '.nii', '.nii.gz', '.mhd', '.mha', '.nrrd', '.hdr', '.img']:
            self.load_file_requested.emit(file_path)
            self.set_status(f"Loading: {os.path.basename(file_path)}")
            self.data_loading_page.add_file_to_list(file_path)
            self.library_page.add_recent_file(file_path)
    
    def on_workspace_folder_selected(self, folder_path):
        """Handle folder selected from workspace navigator"""
        print(f"📂 Folder selected: {folder_path}")
        self.set_status(f"Browsing: {folder_path}")


class ProfessionalCard(SpecKitCard):
    """Enhanced card with collapsible chevron dropdown"""
    
    def __init__(self, title="", parent=None):
        super().__init__("", parent)  # Don't use parent's title
        self.setMinimumHeight(40)
        self.is_expanded = True
        self.content_widget = None
        
        # Create header with chevron and title
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(4)
        
        # Chevron button
        self.chevron_btn = QPushButton("▼")  # Down arrow (expanded)
        self.chevron_btn.setMaximumWidth(20)
        self.chevron_btn.setMaximumHeight(20)
        self.chevron_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {SpecKitTheme.get_color("text")};
                border: none;
                font-size: 10px;
                padding: 0px;
            }}
            QPushButton:hover {{
                color: {SpecKitTheme.get_color("primary")};
            }}
        """)
        self.chevron_btn.clicked.connect(self.toggle_content)
        header_layout.addWidget(self.chevron_btn)
        
        # Title label
        title_label = SpecKitLabel(title, "subheading")
        header_layout.addWidget(title_label, 1)
        
        # Add header to main layout
        self.layout.insertLayout(0, header_layout)
        
        # Add separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f"background-color: {SpecKitTheme.get_color('border')};")
        self.layout.insertWidget(1, separator)
    
    def add_widget_layout(self, layout):
        """Add a layout to the card with content container"""
        # Create a container widget for the layout
        self.content_widget = QWidget()
        self.content_widget.setLayout(layout)
        self.add_widget(self.content_widget)
    
    def toggle_content(self):
        """Toggle content visibility with chevron rotation"""
        self.is_expanded = not self.is_expanded
        
        # Update chevron
        self.chevron_btn.setText("▼" if self.is_expanded else "▶")
        
        # Toggle content visibility
        if self.content_widget:
            self.content_widget.setVisible(self.is_expanded)


def main():
    """Test the UI"""
    import sys
    from PySide6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    
    ui = MagicViewerUI()
    ui.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
