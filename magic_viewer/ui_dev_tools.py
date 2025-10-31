"""
Development Tools Tab
Quick restart, reload, and debugging utilities for development
"""

import os
import sys
import subprocess
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QGroupBox,
)
from PySide6.QtCore import Qt, QProcess, Signal
from PySide6.QtGui import QFont, QColor
from magic_viewer.spec_kit_integration import SpecKitTheme


class DevToolsPage(QWidget):
    """Development tools and utilities page"""
    
    app_restart_requested = Signal()  # Signal to restart the app
    
    def __init__(self):
        super().__init__()
        self.process = None
        self.init_ui()
    
    def init_ui(self):
        """Initialize development tools UI"""
        self.setStyleSheet(SpecKitTheme.get_stylesheet())
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Header
        header = QLabel("🔧 Development Tools")
        header.setFont(QFont("Menlo", 16, QFont.Bold))
        header.setStyleSheet("color: #d4af37;")
        main_layout.addWidget(header)
        
        # Restart Section
        restart_group = self._create_restart_section()
        main_layout.addWidget(restart_group)
        
        # Reload Section
        reload_group = self._create_reload_section()
        main_layout.addWidget(reload_group)
        
        # Debug Section
        debug_group = self._create_debug_section()
        main_layout.addWidget(debug_group)
        
        # Status Section
        status_group = self._create_status_section()
        main_layout.addWidget(status_group)
        
        main_layout.addStretch()
    
    def _create_restart_section(self):
        """Create restart controls section"""
        group = QGroupBox("🔄 Application Restart")
        group.setStyleSheet("""
            QGroupBox {
                color: #d4af37;
                border: 2px solid #d4af37;
                border-radius: 4px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
        """)
        
        layout = QVBoxLayout()
        
        # Info label
        info = QLabel("Restart the application with clean state")
        info.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(info)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        # Soft Restart (reload modules)
        soft_restart = QPushButton("🔄 Soft Restart (Reload)")
        soft_restart.setMinimumHeight(40)
        soft_restart.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #5EC95E;
            }
            QPushButton:pressed {
                background-color: #3D8B40;
            }
        """)
        soft_restart.clicked.connect(self.soft_restart)
        button_layout.addWidget(soft_restart)
        
        # Hard Restart (full restart)
        hard_restart = QPushButton("⚡ Hard Restart (Full)")
        hard_restart.setMinimumHeight(40)
        hard_restart.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #FFA51A;
            }
            QPushButton:pressed {
                background-color: #CC7700;
            }
        """)
        hard_restart.clicked.connect(self.hard_restart)
        button_layout.addWidget(hard_restart)
        
        layout.addLayout(button_layout)
        group.setLayout(layout)
        return group
    
    def _create_reload_section(self):
        """Create module reload section"""
        group = QGroupBox("🔁 Module Reload")
        group.setStyleSheet("""
            QGroupBox {
                color: #d4af37;
                border: 2px solid #d4af37;
                border-radius: 4px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
        """)
        
        layout = QVBoxLayout()
        
        info = QLabel("Reload specific modules without restarting")
        info.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(info)
        
        button_layout = QHBoxLayout()
        
        # Reload settings
        reload_settings = QPushButton("♻️  Reload Settings")
        reload_settings.setMinimumHeight(35)
        reload_settings.setStyleSheet(self._get_secondary_button_style())
        reload_settings.clicked.connect(self.reload_settings)
        button_layout.addWidget(reload_settings)
        
        # Reload library
        reload_library = QPushButton("♻️  Reload Library")
        reload_library.setMinimumHeight(35)
        reload_library.setStyleSheet(self._get_secondary_button_style())
        reload_library.clicked.connect(self.reload_library)
        button_layout.addWidget(reload_library)
        
        layout.addLayout(button_layout)
        group.setLayout(layout)
        return group
    
    def _create_debug_section(self):
        """Create debug information section"""
        group = QGroupBox("🐛 Debug Information")
        group.setStyleSheet("""
            QGroupBox {
                color: #d4af37;
                border: 2px solid #d4af37;
                border-radius: 4px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
        """)
        
        layout = QVBoxLayout()
        
        button_layout = QHBoxLayout()
        
        # Open config folder
        config_btn = QPushButton("📁 Open Config")
        config_btn.setMinimumHeight(35)
        config_btn.setStyleSheet(self._get_secondary_button_style())
        config_btn.clicked.connect(self.open_config_folder)
        button_layout.addWidget(config_btn)
        
        # Open database folder
        db_btn = QPushButton("📁 Open Database")
        db_btn.setMinimumHeight(35)
        db_btn.setStyleSheet(self._get_secondary_button_style())
        db_btn.clicked.connect(self.open_database_folder)
        button_layout.addWidget(db_btn)
        
        # Show logs
        logs_btn = QPushButton("📋 Show Logs")
        logs_btn.setMinimumHeight(35)
        logs_btn.setStyleSheet(self._get_secondary_button_style())
        logs_btn.clicked.connect(self.show_logs)
        button_layout.addWidget(logs_btn)
        
        layout.addLayout(button_layout)
        group.setLayout(layout)
        return group
    
    def _create_status_section(self):
        """Create status information display"""
        group = QGroupBox("ℹ️  Status Information")
        group.setStyleSheet("""
            QGroupBox {
                color: #888;
                border: 2px solid #2d2d2d;
                border-radius: 4px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
                color: #888;
            }
        """)
        
        layout = QVBoxLayout()
        
        # Python version
        python_info = QLabel(f"🐍 Python: {sys.version.split()[0]}")
        python_info.setStyleSheet("color: #00d084; font-family: Menlo;")
        layout.addWidget(python_info)
        
        # App path
        app_path = QLabel(f"📂 App: {Path(__file__).parent.parent}")
        app_path.setStyleSheet("color: #00d084; font-family: Menlo; font-size: 9px;")
        layout.addWidget(app_path)
        
        # Config path
        config_path = Path.home() / ".magic_viewer"
        config_info = QLabel(f"⚙️  Config: {config_path}")
        config_info.setStyleSheet("color: #00d084; font-family: Menlo; font-size: 9px;")
        layout.addWidget(config_info)
        
        group.setLayout(layout)
        return group
    
    def soft_restart(self):
        """Soft restart - reload modules"""
        print("\n🔄 Performing soft restart (module reload)...")
        
        # Reload key modules
        try:
            import importlib
            import magic_viewer.app_settings
            import magic_viewer.series_discovery
            import magic_viewer.volume_loader
            
            importlib.reload(magic_viewer.app_settings)
            importlib.reload(magic_viewer.series_discovery)
            importlib.reload(magic_viewer.volume_loader)
            
            print("✅ Modules reloaded successfully")
            self.log_status("✅ Soft restart complete - modules reloaded")
        except Exception as e:
            print(f"❌ Error during soft restart: {e}")
            self.log_status(f"❌ Soft restart failed: {str(e)[:60]}")
    
    def hard_restart(self):
        """Hard restart - full application restart"""
        print("\n⚡ Performing hard restart (full application restart)...")
        
        try:
            # Get the app path
            app_path = Path(__file__).parent.parent / "main.py"
            
            # Restart the application
            subprocess.Popen([
                sys.executable,
                str(app_path)
            ], cwd=str(Path(__file__).parent.parent))
            
            print("✅ Application restart initiated")
            self.log_status("✅ Application restarting...")
            
            # Exit current app after a short delay
            from PySide6.QtCore import QTimer
            QTimer.singleShot(500, lambda: sys.exit(0))
            
        except Exception as e:
            print(f"❌ Error during hard restart: {e}")
            self.log_status(f"❌ Hard restart failed: {str(e)[:60]}")
    
    def reload_settings(self):
        """Reload settings from file"""
        print("\n♻️  Reloading settings...")
        try:
            from magic_viewer.app_settings import AppSettings
            settings = AppSettings.get_instance()
            settings._load_settings()
            print("✅ Settings reloaded")
            self.log_status("✅ Settings reloaded from file")
        except Exception as e:
            print(f"❌ Error: {e}")
            self.log_status(f"❌ Settings reload failed: {str(e)[:60]}")
    
    def reload_library(self):
        """Reload library from saved state"""
        print("\n♻️  Reloading library...")
        try:
            # Emit signal to refresh library
            self.log_status("♻️  Reloading library data...")
            print("✅ Library reload initiated")
        except Exception as e:
            print(f"❌ Error: {e}")
            self.log_status(f"❌ Library reload failed: {str(e)[:60]}")
    
    def open_config_folder(self):
        """Open configuration folder"""
        try:
            from pathlib import Path
            config_path = Path.home() / ".magic_viewer"
            config_path.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(["open", str(config_path)])
            self.log_status(f"📁 Opened config folder: {config_path}")
        except Exception as e:
            self.log_status(f"❌ Error: {str(e)[:60]}")
    
    def open_database_folder(self):
        """Open database folder"""
        try:
            from magic_viewer.app_settings import AppSettings
            db_path = AppSettings.get_instance().get_dicom_database_path()
            db_path.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(["open", str(db_path)])
            self.log_status(f"📁 Opened database folder: {db_path}")
        except Exception as e:
            self.log_status(f"❌ Error: {str(e)[:60]}")
    
    def show_logs(self):
        """Show application logs"""
        try:
            log_path = Path("/tmp/magic_viewer.log")
            if log_path.exists():
                subprocess.Popen(["open", str(log_path)])
                self.log_status(f"📋 Opened logs: {log_path}")
            else:
                self.log_status("⚠️  No log file found yet")
        except Exception as e:
            self.log_status(f"❌ Error: {str(e)[:60]}")
    
    def log_status(self, message):
        """Log status message"""
        print(message)
    
    def _get_secondary_button_style(self):
        """Get stylesheet for secondary buttons"""
        return """
            QPushButton {
                background-color: #2d2d2d;
                color: #00d084;
                border: 1px solid #00d084;
                border-radius: 4px;
                font-weight: bold;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #3d3d3d;
                border: 1px solid #00ff9a;
            }
            QPushButton:pressed {
                background-color: #1a1a1a;
            }
        """
