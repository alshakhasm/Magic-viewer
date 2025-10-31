"""
AppSettings: Global application settings management.

Handles configuration for:
- DICOM database location (default: ~/Documents/MagicViewer_DICOM_DB)
- UI preferences (theme, window size, etc.)
- File paths and import locations
- Application state

Configuration stored in: ~/.magic_viewer_config.json
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class AppSettings:
    """Global settings manager for Magic Viewer application."""
    
    # Default config file location
    CONFIG_DIR = Path.home() / ".magic_viewer"
    CONFIG_FILE = CONFIG_DIR / "config.json"
    
    # Default database location
    DEFAULT_DATABASE_PATH = Path.home() / "Documents" / "MagicViewer_DICOM_DB"
    
    # Default settings
    DEFAULT_SETTINGS = {
        "dicom_database_path": str(DEFAULT_DATABASE_PATH),
        "last_import_folder": str(Path.home() / "Desktop"),
        "window_width": 1400,
        "window_height": 900,
        "window_maximized": True,
        "theme": "dark",
        "auto_import_on_startup": False,
        "auto_load_last_volume": True,
        "max_cache_size_mb": 1000,
        "show_series_info": True,
        "show_file_info": True,
        "enable_volume_persistence": True,
        "volume_persistence_file": str(Path.home() / ".magic_viewer_library.json"),
    }
    
    _instance = None
    _settings: Dict[str, Any] = {}
    
    def __new__(cls):
        """Singleton pattern - only one settings instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize settings, load from file if exists."""
        if hasattr(self, "_initialized") and self._initialized:
            return
        
        self._initialized = True
        self._load_settings()
    
    @classmethod
    def get_instance(cls) -> "AppSettings":
        """Get singleton instance."""
        return cls()
    
    def _load_settings(self) -> None:
        """Load settings from config file, or use defaults."""
        try:
            if self.CONFIG_FILE.exists():
                with open(self.CONFIG_FILE, "r") as f:
                    self._settings = json.load(f)
                # Merge with defaults to handle new settings in older configs
                merged = self.DEFAULT_SETTINGS.copy()
                merged.update(self._settings)
                self._settings = merged
            else:
                self._settings = self.DEFAULT_SETTINGS.copy()
        except Exception as e:
            print(f"Error loading settings: {e}")
            self._settings = self.DEFAULT_SETTINGS.copy()
    
    def save(self) -> bool:
        """Save current settings to config file."""
        try:
            # Create config directory if needed
            self.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            
            with open(self.CONFIG_FILE, "w") as f:
                json.dump(self._settings, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value."""
        return self._settings.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set a setting value."""
        self._settings[key] = value
    
    def get_dicom_database_path(self) -> Path:
        """Get DICOM database path."""
        path_str = self.get("dicom_database_path", str(self.DEFAULT_DATABASE_PATH))
        return Path(path_str).expanduser()
    
    def set_dicom_database_path(self, path: Path) -> None:
        """Set DICOM database path."""
        self.set("dicom_database_path", str(path))
    
    def get_last_import_folder(self) -> Path:
        """Get last import folder."""
        path_str = self.get("last_import_folder", str(Path.home() / "Desktop"))
        path = Path(path_str).expanduser()
        # Ensure path exists
        if not path.exists():
            path = Path.home() / "Desktop"
        return path
    
    def set_last_import_folder(self, path: Path) -> None:
        """Set last import folder."""
        self.set("last_import_folder", str(path))
    
    def get_window_geometry(self) -> tuple:
        """Get window geometry (width, height, maximized)."""
        return (
            self.get("window_width", self.DEFAULT_SETTINGS["window_width"]),
            self.get("window_height", self.DEFAULT_SETTINGS["window_height"]),
            self.get("window_maximized", self.DEFAULT_SETTINGS["window_maximized"]),
        )
    
    def set_window_geometry(self, width: int, height: int, maximized: bool) -> None:
        """Set window geometry."""
        self.set("window_width", width)
        self.set("window_height", height)
        self.set("window_maximized", maximized)
    
    def get_theme(self) -> str:
        """Get UI theme (dark/light)."""
        return self.get("theme", "dark")
    
    def set_theme(self, theme: str) -> None:
        """Set UI theme."""
        self.set("theme", theme)
    
    def get_volume_persistence_file(self) -> Path:
        """Get volume persistence file path."""
        path_str = self.get("volume_persistence_file", 
                           str(Path.home() / ".magic_viewer_library.json"))
        return Path(path_str).expanduser()
    
    def get_all_settings(self) -> Dict[str, Any]:
        """Get all settings as dictionary."""
        return self._settings.copy()
    
    def reset_to_defaults(self) -> None:
        """Reset all settings to defaults."""
        self._settings = self.DEFAULT_SETTINGS.copy()
    
    def validate_database_path(self, path: Path) -> tuple:
        """
        Validate a database path.
        
        Returns: (is_valid, message)
        """
        try:
            # Check if path is writable
            path.mkdir(parents=True, exist_ok=True)
            
            # Try to create a test file
            test_file = path / ".magic_viewer_test"
            test_file.touch()
            test_file.unlink()
            
            return True, "Valid path"
        except Exception as e:
            return False, f"Cannot write to path: {e}"
    
    def create_default_folders(self) -> bool:
        """Create necessary default folders."""
        try:
            # Create database folder
            db_path = self.get_dicom_database_path()
            db_path.mkdir(parents=True, exist_ok=True)
            
            # Create config folder
            self.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            
            return True
        except Exception as e:
            print(f"Error creating folders: {e}")
            return False
    
    def __repr__(self) -> str:
        """String representation of settings."""
        db_path = self.get_dicom_database_path()
        return f"AppSettings(db={db_path}, config={self.CONFIG_FILE})"


# Module-level convenience functions
def get_settings() -> AppSettings:
    """Get the settings singleton instance."""
    return AppSettings.get_instance()


def save_settings() -> bool:
    """Save current settings."""
    return AppSettings.get_instance().save()


def get_dicom_database_path() -> Path:
    """Convenience function to get DICOM database path."""
    return AppSettings.get_instance().get_dicom_database_path()


def get_theme() -> str:
    """Convenience function to get theme."""
    return AppSettings.get_instance().get_theme()
