"""
Dedicated Pages for Magic Viewer
Contains UI pages for Data Loading and Library Management
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QFileDialog, QProgressBar, QLineEdit, QComboBox,
    QFrame, QScrollArea, QSpinBox, QDoubleSpinBox, QCheckBox, QTreeWidgetItem
)
from PySide6.QtCore import Qt, Signal, QDir, QFileInfo
from PySide6.QtGui import QFont, QIcon
import os

from magic_viewer.spec_kit_integration import (
    SpecKitTheme, SpecKitButton, SpecKitLabel, SpecKitCard
)
from magic_viewer.widgets import ClearableTreeWidget


class DataLoadingPage(QWidget):
    """Page for loading medical imaging data"""
    
    file_loaded = Signal(str)  # Emits file path
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.loaded_files = []
        self.init_ui()
    
    def init_ui(self):
        """Initialize the data loading page"""
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # ===== TITLE =====
        title = SpecKitLabel("📂 Data Loading", "heading")
        layout.addWidget(title)
        
        # ===== FILE BROWSER SECTION =====
        browser_card = SpecKitCard("File Browser")
        browser_layout = QVBoxLayout()
        
        # File info display
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel("📍 Current Path:"))
        self.path_label = SpecKitLabel("/", "small")
        info_layout.addWidget(self.path_label, 1)
        browser_layout.addLayout(info_layout)
        
        # Browse buttons
        btn_layout = QHBoxLayout()
        
        browse_btn = SpecKitButton("📁 Browse Files")
        browse_btn.clicked.connect(self.on_browse_files)
        btn_layout.addWidget(browse_btn)
        
        folder_btn = SpecKitButton("📂 Browse Folder")
        folder_btn.clicked.connect(self.on_browse_folder)
        btn_layout.addWidget(folder_btn)
        
        recent_btn = SpecKitButton("⏰ Recent Files")
        recent_btn.clicked.connect(self.on_show_recent)
        btn_layout.addWidget(recent_btn)
        
        browser_layout.addLayout(btn_layout)
        browser_card.add_widget(QWidget())  # Placeholder
        browser_card.layout.addLayout(browser_layout)
        layout.addWidget(browser_card)
        
        # ===== FILE FORMATS SECTION =====
        format_card = SpecKitCard("Supported Formats")
        format_layout = QVBoxLayout()
        
        formats = [
            "🏥 DICOM (.dcm) - CT, MRI, Ultrasound",
            "🧠 NIfTI (.nii, .nii.gz) - Brain imaging",
            "📊 MetaImage (.mhd, .mha) - Generic medical data",
            "📁 Nrrd (.nrrd, .seg.nrrd) - Structured volume data",
            "🔬 Analyze (.hdr, .img) - Medical imaging format",
        ]
        
        for fmt in formats:
            fmt_label = SpecKitLabel(fmt, "small")
            format_layout.addWidget(fmt_label)
        
        format_card.add_widget(QWidget())
        format_card.layout.addLayout(format_layout)
        layout.addWidget(format_card)
        
        # ===== LOADED FILES SECTION =====
        files_card = SpecKitCard("Loaded Files")
        files_layout = QVBoxLayout()
        
        self.file_list = QListWidget()
        self.file_list.setMaximumHeight(150)
        self.file_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {SpecKitTheme.get_color("background")};
                color: {SpecKitTheme.get_color("text")};
                border: 1px solid {SpecKitTheme.get_color("border")};
                border-radius: 4px;
                padding: 4px;
            }}
            QListWidget::item {{
                padding: 6px;
                border-radius: 3px;
            }}
            QListWidget::item:hover {{
                background-color: {SpecKitTheme.get_color("surface")};
            }}
            QListWidget::item:selected {{
                background-color: {SpecKitTheme.get_color("primary")};
            }}
        """)
        files_layout.addWidget(self.file_list)
        
        files_card.add_widget(QWidget())
        files_card.layout.addLayout(files_layout)
        layout.addWidget(files_card)
        
        # ===== IMPORT OPTIONS =====
        options_card = SpecKitCard("Import Options")
        options_layout = QVBoxLayout()
        
        # Spacing option
        spacing_layout = QHBoxLayout()
        spacing_layout.addWidget(QLabel("Voxel Spacing:"))
        self.spacing_spin = QDoubleSpinBox()
        self.spacing_spin.setValue(1.0)
        self.spacing_spin.setRange(0.1, 10.0)
        spacing_layout.addWidget(self.spacing_spin)
        options_layout.addLayout(spacing_layout)
        
        # Auto-load checkbox
        self.auto_load_check = QCheckBox("Auto-load after selection")
        options_layout.addWidget(self.auto_load_check)
        
        options_card.add_widget(QWidget())
        options_card.layout.addLayout(options_layout)
        layout.addWidget(options_card)
        
        # ===== ACTION BUTTONS =====
        action_layout = QHBoxLayout()
        
        load_btn = SpecKitButton("▶️ Load Selected")
        load_btn.clicked.connect(self.on_load_selected)
        action_layout.addWidget(load_btn)
        
        clear_btn = SpecKitButton("🗑️ Clear All")
        clear_btn.clicked.connect(self.on_clear_files)
        action_layout.addWidget(clear_btn)
        
        layout.addLayout(action_layout)
        
        # Stretch at bottom
        layout.addStretch()
        
        self.setLayout(layout)
    
    def on_browse_files(self):
        """Open file browser dialog"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Medical Imaging File",
            "",
            "All Supported (*.dcm *.nii *.nii.gz *.mhd *.mha *.nrrd *.hdr *.img);;DICOM (*.dcm);;NIfTI (*.nii *.nii.gz);;All (*)"
        )
        if file_path:
            self.add_file_to_list(file_path)
            self.path_label.setText(file_path)
            self.file_loaded.emit(file_path)
    
    def on_browse_folder(self):
        """Open folder browser dialog"""
        folder_path = QFileDialog.getExistingDirectory(
            self,
            "Select Folder with Medical Imaging Files"
        )
        if folder_path:
            self.path_label.setText(folder_path)
    
    def on_show_recent(self):
        """Show recent files (placeholder)"""
        pass
    
    def add_file_to_list(self, file_path):
        """Add file to the loaded files list"""
        if file_path not in self.loaded_files:
            self.loaded_files.append(file_path)
            item = QListWidgetItem(f"📄 {file_path.split('/')[-1]}")
            item.setData(Qt.UserRole, file_path)
            self.file_list.addItem(item)
    
    def on_load_selected(self):
        """Load selected file"""
        current_item = self.file_list.currentItem()
        if current_item:
            file_path = current_item.data(Qt.UserRole)
            self.file_loaded.emit(file_path)
            print(f"✅ Loading: {file_path}")
    
    def on_clear_files(self):
        """Clear all loaded files"""
        self.file_list.clear()
        self.loaded_files.clear()
        print("🗑️ Cleared all files")


class LibraryPage(QWidget):
    """Page for managing library, sessions, and recent files"""
    
    session_selected = Signal(str)  # Emits session path
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.sessions = []
        self.init_ui()
    
    def init_ui(self):
        """Initialize the library page"""
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # ===== TITLE =====
        title = SpecKitLabel("📚 Library & Sessions", "heading")
        layout.addWidget(title)
        
        # ===== SESSIONS SECTION =====
        sessions_card = SpecKitCard("Saved Sessions")
        sessions_layout = QVBoxLayout()
        
        # Session list
        self.session_list = QListWidget()
        self.session_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {SpecKitTheme.get_color("background")};
                color: {SpecKitTheme.get_color("text")};
                border: 1px solid {SpecKitTheme.get_color("border")};
                border-radius: 4px;
                padding: 4px;
            }}
            QListWidget::item {{
                padding: 8px;
                border-radius: 3px;
            }}
            QListWidget::item:hover {{
                background-color: {SpecKitTheme.get_color("surface")};
            }}
            QListWidget::item:selected {{
                background-color: {SpecKitTheme.get_color("primary")};
            }}
        """)
        sessions_layout.addWidget(self.session_list)
        
        sessions_card.add_widget(QWidget())
        sessions_card.layout.addLayout(sessions_layout)
        layout.addWidget(sessions_card)
        
        # ===== SESSION ACTIONS =====
        actions_card = SpecKitCard("Session Management")
        actions_layout = QVBoxLayout()
        
        # Action buttons
        btn_layout = QHBoxLayout()
        
        new_session_btn = SpecKitButton("➕ New Session")
        new_session_btn.clicked.connect(self.on_new_session)
        btn_layout.addWidget(new_session_btn)
        
        open_session_btn = SpecKitButton("📂 Open Session")
        open_session_btn.clicked.connect(self.on_open_session)
        btn_layout.addWidget(open_session_btn)
        
        save_session_btn = SpecKitButton("💾 Save Session")
        save_session_btn.clicked.connect(self.on_save_session)
        btn_layout.addWidget(save_session_btn)
        
        actions_layout.addLayout(btn_layout)
        
        # Delete session button
        delete_layout = QHBoxLayout()
        delete_session_btn = SpecKitButton("🗑️ Delete Session")
        delete_session_btn.clicked.connect(self.on_delete_session)
        delete_layout.addWidget(delete_session_btn)
        delete_layout.addStretch()
        actions_layout.addLayout(delete_layout)
        
        actions_card.add_widget(QWidget())
        actions_card.layout.addLayout(actions_layout)
        layout.addWidget(actions_card)
        
        # ===== VOLUMES SECTION =====
        volumes_card = SpecKitCard("Loaded Volumes")
        volumes_layout = QVBoxLayout()
        
        self.volume_list = QListWidget()
        self.volume_list.setMaximumHeight(120)
        self.volume_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {SpecKitTheme.get_color("background")};
                color: {SpecKitTheme.get_color("text")};
                border: 1px solid {SpecKitTheme.get_color("border")};
                border-radius: 4px;
                padding: 4px;
            }}
        """)
        volumes_layout.addWidget(self.volume_list)
        
        volumes_card.add_widget(QWidget())
        volumes_card.layout.addLayout(volumes_layout)
        layout.addWidget(volumes_card)
        
        # ===== METADATA SECTION =====
        metadata_card = SpecKitCard("Volume Metadata")
        metadata_layout = QVBoxLayout()
        
        metadata_info = [
            "Dimensions: -",
            "Data Type: -",
            "Voxel Size: -",
            "File Size: -",
        ]
        
        for info in metadata_info:
            info_label = SpecKitLabel(info, "small")
            metadata_layout.addWidget(info_label)
        
        metadata_card.add_widget(QWidget())
        metadata_card.layout.addLayout(metadata_layout)
        layout.addWidget(metadata_card)
        
        # ===== RECENT FILES SECTION =====
        recent_card = SpecKitCard("Recent Files")
        recent_layout = QVBoxLayout()
        
        self.recent_list = QListWidget()
        self.recent_list.setMaximumHeight(100)
        self.recent_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {SpecKitTheme.get_color("background")};
                color: {SpecKitTheme.get_color("text")};
                border: 1px solid {SpecKitTheme.get_color("border")};
                border-radius: 4px;
                padding: 4px;
            }}
        """)
        recent_layout.addWidget(self.recent_list)
        
        recent_card.add_widget(QWidget())
        recent_card.layout.addLayout(recent_layout)
        layout.addWidget(recent_card)
        
        # Stretch at bottom
        layout.addStretch()
        
        self.setLayout(layout)
    
    def on_new_session(self):
        """Create new session"""
        print("➕ Creating new session...")
        item = QListWidgetItem("🔄 Untitled Session")
        self.session_list.addItem(item)
    
    def on_open_session(self):
        """Open session"""
        current_item = self.session_list.currentItem()
        if current_item:
            print(f"📂 Opening session: {current_item.text()}")
            self.session_selected.emit(current_item.text())
    
    def on_save_session(self):
        """Save current session"""
        print("💾 Saving session...")
    
    def on_delete_session(self):
        """Delete selected session"""
        current_item = self.session_list.currentItem()
        if current_item:
            self.session_list.takeItem(self.session_list.row(current_item))
            print(f"🗑️ Deleted session: {current_item.text()}")
    
    def add_volume(self, volume_name):
        """Add volume to the list"""
        item = QListWidgetItem(f"📊 {volume_name}")
        self.volume_list.addItem(item)
    
    def add_recent_file(self, file_path):
        """Add file to recent list"""
        file_name = file_path.split('/')[-1]
        item = QListWidgetItem(f"📄 {file_name}")
        item.setData(Qt.UserRole, file_path)
        self.recent_list.insertItem(0, item)  # Insert at top
        
        # Keep only last 10 files
        if self.recent_list.count() > 10:
            self.recent_list.takeItem(self.recent_list.count() - 1)


class WorkspaceNavigator(QWidget):
    """Workspace folder navigator with tree view"""
    
    file_selected = Signal(str)  # Emits file path
    folder_selected = Signal(str)  # Emits folder path
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_path = os.path.expanduser("~")
        self.init_ui()
    
    def init_ui(self):
        """Initialize the workspace navigator"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(12, 12, 12, 12)
        
        # ===== TITLE =====
        title = SpecKitLabel("🗂️ Workspace", "heading")
        layout.addWidget(title)
        
        # ===== PATH NAVIGATION =====
        path_card = SpecKitCard("Current Location")
        path_layout = QVBoxLayout()
        
        # Path display
        self.path_label = SpecKitLabel(self.current_path, "small")
        self.path_label.setWordWrap(True)
        path_layout.addWidget(self.path_label)
        
        # Navigation buttons
        nav_layout = QHBoxLayout()
        
        home_btn = SpecKitButton("🏠 Home")
        home_btn.clicked.connect(self.on_home)
        nav_layout.addWidget(home_btn)
        
        up_btn = SpecKitButton("⬆️ Up")
        up_btn.clicked.connect(self.on_up)
        nav_layout.addWidget(up_btn)
        
        refresh_btn = SpecKitButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.on_refresh)
        nav_layout.addWidget(refresh_btn)
        
        path_layout.addLayout(nav_layout)
        path_card.add_widget(QWidget())
        path_card.layout.addLayout(path_layout)
        layout.addWidget(path_card)
        
        # ===== FOLDER TREE =====
        tree_card = SpecKitCard("Folders")
        tree_layout = QVBoxLayout()
        
        self.tree = ClearableTreeWidget()
        self.tree.setHeaderLabels(["Name", "Type", "Size"])
        self.tree.setColumnCount(3)
        self.tree.setColumnWidth(0, 180)
        self.tree.setColumnWidth(1, 60)
        self.tree.setStyleSheet(f"""
            QTreeWidget {{
                background-color: {SpecKitTheme.get_color("background")};
                color: {SpecKitTheme.get_color("text")};
                border: 1px solid {SpecKitTheme.get_color("border")};
                border-radius: 4px;
                padding: 4px;
            }}
            QTreeWidget::item {{
                padding: 4px;
            }}
            QTreeWidget::item:hover {{
                background-color: {SpecKitTheme.get_color("surface")};
            }}
            QTreeWidget::item:selected {{
                background-color: {SpecKitTheme.get_color("primary")};
            }}
        """)
        self.tree.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.tree.itemClicked.connect(self.on_item_clicked)
        tree_layout.addWidget(self.tree)
        
        tree_card.add_widget(QWidget())
        tree_card.layout.addLayout(tree_layout)
        layout.addWidget(tree_card)
        
        # ===== QUICK ACCESS =====
        quick_card = SpecKitCard("Quick Access")
        quick_layout = QVBoxLayout()
        
        quick_buttons = [
            ("📥 Downloads", os.path.expanduser("~/Downloads")),
            ("📄 Documents", os.path.expanduser("~/Documents")),
            ("🖼️ Pictures", os.path.expanduser("~/Pictures")),
            ("🎥 Movies", os.path.expanduser("~/Movies")),
        ]
        
        for btn_text, path in quick_buttons:
            btn = SpecKitButton(btn_text)
            btn.setMaximumHeight(28)
            btn.clicked.connect(lambda checked, p=path: self.on_quick_access(p))
            quick_layout.addWidget(btn)
        
        quick_card.add_widget(QWidget())
        quick_card.layout.addLayout(quick_layout)
        layout.addWidget(quick_card)
        
        # Stretch at bottom
        layout.addStretch()
        
        self.setLayout(layout)
        self.load_directory(self.current_path)
    
    def load_directory(self, path):
        """Load directory contents into tree"""
        self.current_path = path
        self.path_label.setText(path)
        self.tree.clear()
        
        try:
            # List contents
            items = sorted(os.listdir(path))
            
            for item_name in items:
                # Skip hidden files and common non-essential folders
                if item_name.startswith('.'):
                    continue
                
                item_path = os.path.join(path, item_name)
                
                try:
                    if os.path.isdir(item_path):
                        # It's a folder
                        tree_item = QTreeWidgetItem()
                        tree_item.setText(0, f"📁 {item_name}")
                        tree_item.setText(1, "Folder")
                        tree_item.setData(2, Qt.UserRole, item_path)
                        self.tree.addTopLevelItem(tree_item)
                    else:
                        # It's a file
                        file_size = os.path.getsize(item_path)
                        size_str = self.format_size(file_size)
                        
                        # Get file extension
                        _, ext = os.path.splitext(item_name)
                        
                        # Determine icon
                        if ext.lower() in ['.dcm', '.nii', '.nii.gz', '.mhd', '.mha', '.nrrd']:
                            icon = "🏥"
                        elif ext.lower() in ['.py']:
                            icon = "🐍"
                        elif ext.lower() in ['.txt', '.md']:
                            icon = "📝"
                        elif ext.lower() in ['.json', '.yaml', '.yml']:
                            icon = "⚙️"
                        else:
                            icon = "📄"
                        
                        tree_item = QTreeWidgetItem()
                        tree_item.setText(0, f"{icon} {item_name}")
                        tree_item.setText(1, ext[1:].upper() if ext else "File")
                        tree_item.setText(2, size_str)
                        tree_item.setData(0, Qt.UserRole, item_path)
                        self.tree.addTopLevelItem(tree_item)
                except (PermissionError, OSError):
                    pass
        
        except PermissionError:
            self.show_error("Permission Denied", f"Cannot access {path}")
    
    def on_item_double_clicked(self, item, column):
        """Handle double-click on tree item"""
        path = item.data(2, Qt.UserRole) or item.data(0, Qt.UserRole)
        if path and os.path.isdir(path):
            self.load_directory(path)
            self.folder_selected.emit(path)
        elif path:
            self.file_selected.emit(path)
            print(f"📂 Selected file: {path}")
    
    def on_item_clicked(self, item, column):
        """Handle single click on tree item"""
        path = item.data(2, Qt.UserRole) or item.data(0, Qt.UserRole)
        if path:
            self.path_label.setText(path)
    
    def on_home(self):
        """Navigate to home directory"""
        home_path = os.path.expanduser("~")
        self.load_directory(home_path)
    
    def on_up(self):
        """Navigate to parent directory"""
        parent = os.path.dirname(self.current_path)
        if parent != self.current_path:  # Avoid infinite loop at root
            self.load_directory(parent)
    
    def on_refresh(self):
        """Refresh current directory"""
        self.load_directory(self.current_path)
    
    def on_quick_access(self, path):
        """Navigate to quick access path"""
        if os.path.exists(path):
            self.load_directory(path)
        else:
            self.show_error("Not Found", f"Path does not exist: {path}")
    
    def show_error(self, title, message):
        """Show error message"""
        print(f"❌ {title}: {message}")
    
    @staticmethod
    def format_size(size_bytes):
        """Format bytes to human readable size"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"
