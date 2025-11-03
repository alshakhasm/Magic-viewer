"""
Magic Viewer - Main App with Library Page and DICOM Viewer
Integrated application with tab-based navigation
"""

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QPushButton,
    QTabBar,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
import sys
from magic_viewer.spec_kit_integration import SpecKitTheme
from magic_viewer.ui_library_page import LibraryPage
from magic_viewer.ui_dicom_viewer import DicomViewerUI
from magic_viewer.settings_dialog import SettingsDialog
from magic_viewer.ui_dev_tools import DevToolsPage


class MagicViewerApp(QMainWindow):
    """Main Magic Viewer application with library and viewer pages"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Magic Viewer - Medical Imaging Suite")
        self.setGeometry(50, 50, 1920, 1080)

        # Enable drag and drop
        self.setAcceptDrops(True)

        # Apply theme
        self.setStyleSheet(SpecKitTheme.get_stylesheet())

        # Initialize pages
        self.library_page = LibraryPage()
        self.viewer_page = DicomViewerUI()
        self.dev_tools_page = DevToolsPage()

        # Build UI
        self.init_ui()

        # Connect signals
        self.connect_signals()

    def init_ui(self):
        """Initialize user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Top bar with tabs
        top_bar = self._create_top_bar()
        main_layout.addWidget(top_bar)

        # Tab widget for pages (hidden - tabs in top bar)
        self.tabs = QTabWidget()
        self.tabs.setTabBar(QTabBar())
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: #1a1a1a;
            }
            QTabBar {
                background-color: transparent;
            }
        """)

        # Add pages to tabs
        self.tabs.addTab(self.library_page, "📚 Library Browser")
        self.tabs.addTab(self.viewer_page, "👁️  DICOM Viewer")
        self.tabs.addTab(self.dev_tools_page, "⚙️  Development")
        
        # Hide tab bar (we're using top bar instead)
        self.tabs.tabBar().hide()

        main_layout.addWidget(self.tabs)

        # Initialize layout buttons as hidden (library page is default)
        self._hide_layout_buttons()

    def _create_top_bar(self):
        """Create top navigation bar with tabs and layout options"""
        bar = QWidget()
        bar.setMaximumHeight(60)
        bar.setStyleSheet("""
            QWidget {
                background-color: #242424;
                border-bottom: 3px solid #d4af37;
            }
        """)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(15, 5, 15, 5)
        layout.setSpacing(0)

        # Title
        title = QPushButton("🎬 Magic Viewer")
        title.setFont(QFont("Menlo", 14, QFont.Bold))
        title.setEnabled(False)
        title.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #d4af37;
                border: none;
                padding: 0px;
            }
        """)
        layout.addWidget(title, 0)

        layout.addSpacing(30)

        # Tab buttons
        self.lib_btn = QPushButton("📚 Library Browser")
        self.lib_btn.setFont(QFont("Menlo", 11, QFont.Bold))
        self.lib_btn.setMinimumHeight(50)
        self.lib_btn.setMinimumWidth(200)
        self.lib_btn.setStyleSheet("""
            QPushButton {
                background-color: #00d084;
                color: #1a1a1a;
                border: none;
                border-radius: 0px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00ff9a;
            }
            QPushButton:pressed {
                background-color: #00a860;
            }
        """)
        self.lib_btn.clicked.connect(self.switch_to_library)
        layout.addWidget(self.lib_btn, 0)

        self.viewer_btn = QPushButton("👁️  DICOM Viewer")
        self.viewer_btn.setFont(QFont("Menlo", 11, QFont.Bold))
        self.viewer_btn.setMinimumHeight(50)
        self.viewer_btn.setMinimumWidth(200)
        self.viewer_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: none;
                border-radius: 0px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
            QPushButton:pressed {
                background-color: #1a1a1a;
            }
        """)
        self.viewer_btn.clicked.connect(self.switch_to_viewer)
        layout.addWidget(self.viewer_btn, 0)

        layout.addStretch()

        # Layout options
        self.layout_label = QPushButton("📐 Layout:")
        self.layout_label.setFont(QFont("Menlo", 10, QFont.Bold))
        self.layout_label.setEnabled(False)
        self.layout_label.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #d4af37;
                border: none;
                padding: 0px 10px;
            }
        """)
        layout.addWidget(self.layout_label, 0)

        # 2D Layout button
        self.layout_2d = QPushButton("2D")
        self.layout_2d.setFont(QFont("Menlo", 9, QFont.Bold))
        self.layout_2d.setMinimumHeight(40)
        self.layout_2d.setMaximumWidth(60)
        self.layout_2d.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: 1px solid #d4af37;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
        """)
        self.layout_2d.clicked.connect(self.set_layout_2d)
        layout.addWidget(self.layout_2d, 0)

        # 3UP Layout button (3-plane view)
        self.layout_3up = QPushButton("3UP")
        self.layout_3up.setFont(QFont("Menlo", 9, QFont.Bold))
        self.layout_3up.setMinimumHeight(40)
        self.layout_3up.setMaximumWidth(60)
        self.layout_3up.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: 1px solid #d4af37;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
        """)
        self.layout_3up.clicked.connect(self.set_layout_3up)
        layout.addWidget(self.layout_3up, 0)

        # 3D Layout button
        self.layout_3d = QPushButton("3D")
        self.layout_3d.setFont(QFont("Menlo", 9, QFont.Bold))
        self.layout_3d.setMinimumHeight(40)
        self.layout_3d.setMaximumWidth(60)
        self.layout_3d.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: 1px solid #d4af37;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
        """)
        self.layout_3d.clicked.connect(self.set_layout_3d)
        layout.addWidget(self.layout_3d, 0)

        # 4UP Layout button
        self.layout_4up = QPushButton("4UP")
        self.layout_4up.setFont(QFont("Menlo", 9, QFont.Bold))
        self.layout_4up.setMinimumHeight(40)
        self.layout_4up.setMaximumWidth(60)
        self.layout_4up.setStyleSheet("""
            QPushButton {
                background-color: #d4af37;
                color: #1a1a1a;
                border: 1px solid #d4af37;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e6c75f;
            }
        """)
        self.layout_4up.clicked.connect(self.set_layout_4up)
        layout.addWidget(self.layout_4up, 0)

        # GRID Layout button (4x2 sequential slices)
        self.layout_grid = QPushButton("GRID")
        self.layout_grid.setFont(QFont("Menlo", 9, QFont.Bold))
        self.layout_grid.setMinimumHeight(40)
        self.layout_grid.setMaximumWidth(70)
        self.layout_grid.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: 1px solid #d4af37;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
        """)
        self.layout_grid.clicked.connect(self.set_layout_grid)
        layout.addWidget(self.layout_grid, 0)

        layout.addSpacing(20)

        # Info
        info = QPushButton("Medical Imaging Suite")
        info.setFont(QFont("Menlo", 10))
        info.setEnabled(False)
        info.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #00a860;
                border: none;
                padding: 0px;
            }
        """)
        layout.addWidget(info, 0)

        layout.addSpacing(20)

        # Dev Tools button
        self.dev_btn = QPushButton("⚙️  Development")
        self.dev_btn.setFont(QFont("Menlo", 9, QFont.Bold))
        self.dev_btn.setMinimumHeight(40)
        self.dev_btn.setMaximumWidth(150)
        self.dev_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: 1px solid #d4af37;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
            QPushButton:pressed {
                background-color: #1a1a1a;
            }
        """)
        self.dev_btn.clicked.connect(self.switch_to_dev_tools)
        layout.addWidget(self.dev_btn, 0)

        layout.addSpacing(10)

        # Settings button
        self.settings_btn = QPushButton("⚙️  Settings")
        self.settings_btn.setFont(QFont("Menlo", 9, QFont.Bold))
        self.settings_btn.setMinimumHeight(40)
        self.settings_btn.setMaximumWidth(120)
        self.settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d5a5a;
                color: #00d084;
                border: 1px solid #00a860;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d7a7a;
            }
            QPushButton:pressed {
                background-color: #1d4a4a;
            }
        """)
        self.settings_btn.clicked.connect(self.open_settings)
        layout.addWidget(self.settings_btn, 0)

        return bar

    def connect_signals(self):
        """Connect signals between pages"""
        # When a file is selected in library, show it in viewer
        self.library_page.series_loaded.connect(self.on_file_loaded)
        self.library_page.file_selected.connect(self.on_file_selected)
        self.viewer_page.study_closed.connect(self.on_study_closed)

    def open_settings(self):
        """Open settings dialog"""
        try:
            dialog = SettingsDialog(self)
            dialog.exec()
        except Exception as e:
            print(f"Error opening settings: {e}")

    def switch_to_library(self):
        """Switch to library tab"""
        self.tabs.setCurrentIndex(0)
        self.lib_btn.setStyleSheet("""
            QPushButton {
                background-color: #00d084;
                color: #1a1a1a;
                border: none;
                border-radius: 0px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00ff9a;
            }
        """)
        self.viewer_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: none;
                border-radius: 0px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
        """)
        # Hide layout buttons in library view
        self._hide_layout_buttons()

    def switch_to_viewer(self):
        """Switch to viewer tab"""
        self.tabs.setCurrentIndex(1)
        self.viewer_btn.setStyleSheet("""
            QPushButton {
                background-color: #00d084;
                color: #1a1a1a;
                border: none;
                border-radius: 0px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00ff9a;
            }
        """)
        self.lib_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: none;
                border-radius: 0px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
        """)
        # Show layout buttons in viewer view
        self._show_layout_buttons()

    def switch_to_dev_tools(self):
        """Switch to development tools tab"""
        self.tabs.setCurrentIndex(2)
        self.dev_btn.setStyleSheet("""
            QPushButton {
                background-color: #00d084;
                color: #1a1a1a;
                border: none;
                border-radius: 0px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00ff9a;
            }
        """)
        self.lib_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: none;
                border-radius: 0px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
        """)
        self.viewer_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: none;
                border-radius: 0px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
        """)
        # Hide layout buttons in dev tools view
        self._hide_layout_buttons()

    def set_layout_2d(self):
        """Switch to 2D layout"""
        self.update_layout_buttons(self.layout_2d)
        if hasattr(self.viewer_page, 'set_layout_2d'):
            self.viewer_page.set_layout_2d()

    def set_layout_3up(self):
        """Switch to 3UP layout (3-plane view)"""
        self.update_layout_buttons(self.layout_3up)
        if hasattr(self.viewer_page, 'set_layout_3up'):
            self.viewer_page.set_layout_3up()

    def set_layout_3d(self):
        """Switch to 3D layout"""
        self.update_layout_buttons(self.layout_3d)
        if hasattr(self.viewer_page, 'set_layout_3d'):
            self.viewer_page.set_layout_3d()

    def set_layout_4up(self):
        """Switch to 4UP layout"""
        self.update_layout_buttons(self.layout_4up)
        if hasattr(self.viewer_page, 'set_layout_4up'):
            self.viewer_page.set_layout_4up()

    def set_layout_grid(self):
        """Switch to GRID layout (4x2 sequential slices)"""
        self.update_layout_buttons(self.layout_grid)
        if hasattr(self.viewer_page, 'set_layout_grid'):
            self.viewer_page.set_layout_grid()

    def update_layout_buttons(self, active_button):
        """Update layout button styling - highlight active, dim inactive"""
        active_style = """
            QPushButton {
                background-color: #d4af37;
                color: #1a1a1a;
                border: 1px solid #d4af37;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e6c75f;
            }
        """
        inactive_style = """
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: 1px solid #d4af37;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
            }
        """
        
        # Set all buttons to inactive, then set active button to active
        for btn in [self.layout_2d, self.layout_3up, self.layout_3d, self.layout_4up, self.layout_grid]:
            btn.setStyleSheet(inactive_style)
        
        active_button.setStyleSheet(active_style)

    def _hide_layout_buttons(self):
        """Hide layout buttons when in library view"""
        self.layout_label.hide()
        self.layout_2d.hide()
        self.layout_3up.hide()
        self.layout_3d.hide()
        self.layout_4up.hide()
        self.layout_grid.hide()

    def _show_layout_buttons(self):
        """Show layout buttons when in viewer view"""
        self.layout_label.show()
        self.layout_2d.show()
        self.layout_3up.show()
        self.layout_3d.show()
        self.layout_4up.show()
        self.layout_grid.show()

    def on_file_selected(self, file_path):
        """Handle file selection from library"""
        print(f"File selected: {file_path}")
        # Can add auto-preview here if needed

    def on_file_loaded(self, file_info):
        """Handle file loaded from library"""
        print(f"File loaded: {file_info['path']}")
        # Switch to viewer tab
        self.tabs.setCurrentIndex(1)
        self.switch_to_viewer()
        # Pass data to viewer
        if hasattr(self.viewer_page, 'on_dicom_loaded'):
            self.viewer_page.on_dicom_loaded(file_info)
        else:
            self.viewer_page.log_status(f"Loaded: {file_info['path']}")

    def dragEnterEvent(self, event):
        """Handle drag enter - accept file drops"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        """Handle drag move"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        """Handle drop - route to library page"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            # Switch to library tab and process drop there
            self.tabs.setCurrentIndex(0)
            # Forward to library page
            self.library_page.dropEvent(event)
        else:
            event.ignore()

    def on_study_closed(self):
        """Return to library view when the viewer closes a study."""
        self.switch_to_library()


if __name__ == "__main__":
    app = None
    window = None

    try:
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance() or QApplication(sys.argv)
        window = MagicViewerApp()
        window.show()
        sys.exit(app.exec())
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
