"""
SettingsDialog: PySide6 UI for configuring application settings.

Allows users to:
- Choose DICOM database location
- Configure UI preferences
- Manage cache settings
- Reset to defaults
"""

from pathlib import Path
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QComboBox, QSpinBox, QFileDialog,
    QTabWidget, QWidget, QMessageBox, QFormLayout, QGroupBox
)
from PySide6.QtCore import Qt

from magic_viewer.app_settings import AppSettings


class SettingsDialog(QDialog):
    """Settings configuration dialog."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Magic Viewer Settings")
        self.setGeometry(100, 100, 600, 500)
        self.settings = AppSettings.get_instance()
        
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout()
        
        # Create tabs
        tabs = QTabWidget()
        tabs.addTab(self.create_database_tab(), "Database")
        tabs.addTab(self.create_ui_tab(), "UI")
        tabs.addTab(self.create_advanced_tab(), "Advanced")
        
        layout.addWidget(tabs)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        reset_btn = QPushButton("Reset to Defaults")
        reset_btn.clicked.connect(self.reset_to_defaults)
        button_layout.addWidget(reset_btn)
        
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save Settings")
        save_btn.setStyleSheet("background-color: #4CAF50; color: white;")
        save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def create_database_tab(self) -> QWidget:
        """Create Database settings tab."""
        widget = QWidget()
        layout = QFormLayout()
        
        # DICOM Database Path
        path_layout = QHBoxLayout()
        self.db_path_input = QLineEdit()
        self.db_path_input.setReadOnly(True)
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self.browse_database_path)
        path_layout.addWidget(self.db_path_input)
        path_layout.addWidget(browse_btn)
        layout.addRow("DICOM Database Location:", path_layout)
        
        # Info label
        info_label = QLabel(
            "Choose where to store imported DICOM series.\n"
            "Default: ~/Documents/MagicViewer_DICOM_DB"
        )
        info_label.setStyleSheet("color: #888; font-size: 11px;")
        layout.addRow("", info_label)
        
        layout.addSpacing(20)
        
        # Max Cache Size
        self.cache_size_spinbox = QSpinBox()
        self.cache_size_spinbox.setMinimum(100)
        self.cache_size_spinbox.setMaximum(50000)
        self.cache_size_spinbox.setSuffix(" MB")
        layout.addRow("Max Cache Size:", self.cache_size_spinbox)
        
        # Auto Import
        self.auto_import_checkbox = QCheckBox("Auto-scan folders on startup")
        layout.addRow("Auto Import:", self.auto_import_checkbox)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_ui_tab(self) -> QWidget:
        """Create UI settings tab."""
        widget = QWidget()
        layout = QFormLayout()
        
        # Theme
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        layout.addRow("Theme:", self.theme_combo)
        
        # Window Size
        size_layout = QHBoxLayout()
        self.width_spinbox = QSpinBox()
        self.width_spinbox.setMinimum(800)
        self.width_spinbox.setMaximum(3840)
        self.height_spinbox = QSpinBox()
        self.height_spinbox.setMinimum(600)
        self.height_spinbox.setMaximum(2160)
        size_layout.addWidget(QLabel("Width:"))
        size_layout.addWidget(self.width_spinbox)
        size_layout.addWidget(QLabel("Height:"))
        size_layout.addWidget(self.height_spinbox)
        layout.addRow("Window Size:", size_layout)
        
        # Maximized
        self.maximized_checkbox = QCheckBox("Start maximized")
        layout.addRow("", self.maximized_checkbox)
        
        # Show series info
        self.show_series_checkbox = QCheckBox("Show series information")
        layout.addRow("", self.show_series_checkbox)
        
        # Show file info
        self.show_file_checkbox = QCheckBox("Show file information")
        layout.addRow("", self.show_file_checkbox)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_advanced_tab(self) -> QWidget:
        """Create Advanced settings tab."""
        widget = QWidget()
        layout = QFormLayout()
        
        # Enable volume persistence
        self.persistence_checkbox = QCheckBox("Enable volume library persistence")
        layout.addRow("", self.persistence_checkbox)
        
        # Auto load last volume
        self.auto_load_checkbox = QCheckBox("Auto-load last volume on startup")
        layout.addRow("", self.auto_load_checkbox)
        
        layout.addSpacing(20)
        
        # Info group
        info_group = QGroupBox("Settings Location")
        info_layout = QFormLayout()
        
        config_file = QLineEdit()
        config_file.setText(str(AppSettings.CONFIG_FILE))
        config_file.setReadOnly(True)
        info_layout.addRow("Config File:", config_file)
        
        db_path = QLineEdit()
        db_path.setText(str(self.settings.get_dicom_database_path()))
        db_path.setReadOnly(True)
        info_layout.addRow("Database Path:", db_path)
        
        info_group.setLayout(info_layout)
        layout.addRow(info_group)
        
        layout.addSpacing(20)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        open_config_btn = QPushButton("Open Config Folder")
        open_config_btn.clicked.connect(self.open_config_folder)
        open_db_btn = QPushButton("Open Database Folder")
        open_db_btn.clicked.connect(self.open_database_folder)
        buttons_layout.addWidget(open_config_btn)
        buttons_layout.addWidget(open_db_btn)
        layout.addRow("", buttons_layout)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def load_settings(self):
        """Load current settings into UI."""
        settings = self.settings.get_all_settings()
        
        # Database tab
        self.db_path_input.setText(str(self.settings.get_dicom_database_path()))
        self.cache_size_spinbox.setValue(settings.get("max_cache_size_mb", 1000))
        self.auto_import_checkbox.setChecked(settings.get("auto_import_on_startup", False))
        
        # UI tab
        theme = settings.get("theme", "dark").lower()
        self.theme_combo.setCurrentText("Dark" if theme == "dark" else "Light")
        self.width_spinbox.setValue(settings.get("window_width", 1400))
        self.height_spinbox.setValue(settings.get("window_height", 900))
        self.maximized_checkbox.setChecked(settings.get("window_maximized", True))
        self.show_series_checkbox.setChecked(settings.get("show_series_info", True))
        self.show_file_checkbox.setChecked(settings.get("show_file_info", True))
        
        # Advanced tab
        self.persistence_checkbox.setChecked(settings.get("enable_volume_persistence", True))
        self.auto_load_checkbox.setChecked(settings.get("auto_load_last_volume", True))
    
    def browse_database_path(self):
        """Browse for database path."""
        current_path = self.settings.get_dicom_database_path()
        new_path = QFileDialog.getExistingDirectory(
            self,
            "Select DICOM Database Location",
            str(current_path),
            QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
        )
        
        if new_path:
            new_path = Path(new_path)
            # Validate path
            is_valid, message = self.settings.validate_database_path(new_path)
            if is_valid:
                self.db_path_input.setText(str(new_path))
            else:
                QMessageBox.warning(self, "Invalid Path", message)
    
    def open_config_folder(self):
        """Open config folder in Finder."""
        import subprocess
        subprocess.Popen(["open", str(AppSettings.CONFIG_DIR)])
    
    def open_database_folder(self):
        """Open database folder in Finder."""
        import subprocess
        subprocess.Popen(["open", str(self.settings.get_dicom_database_path())])
    
    def save_settings(self):
        """Save settings and close dialog."""
        # Database tab
        new_db_path = Path(self.db_path_input.text())
        is_valid, message = self.settings.validate_database_path(new_db_path)
        if not is_valid:
            QMessageBox.warning(self, "Invalid Database Path", message)
            return
        
        self.settings.set_dicom_database_path(new_db_path)
        self.settings.set("max_cache_size_mb", self.cache_size_spinbox.value())
        self.settings.set("auto_import_on_startup", self.auto_import_checkbox.isChecked())
        
        # UI tab
        theme = "dark" if self.theme_combo.currentText() == "Dark" else "light"
        self.settings.set_theme(theme)
        self.settings.set_window_geometry(
            self.width_spinbox.value(),
            self.height_spinbox.value(),
            self.maximized_checkbox.isChecked()
        )
        self.settings.set("show_series_info", self.show_series_checkbox.isChecked())
        self.settings.set("show_file_info", self.show_file_checkbox.isChecked())
        
        # Advanced tab
        self.settings.set("enable_volume_persistence", self.persistence_checkbox.isChecked())
        self.settings.set("auto_load_last_volume", self.auto_load_checkbox.isChecked())
        
        # Save to file
        if self.settings.save():
            QMessageBox.information(self, "Success", "Settings saved successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to save settings")
    
    def reset_to_defaults(self):
        """Reset settings to defaults."""
        reply = QMessageBox.question(
            self,
            "Reset to Defaults",
            "Reset all settings to defaults?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.settings.reset_to_defaults()
            self.load_settings()
            QMessageBox.information(self, "Success", "Settings reset to defaults")
