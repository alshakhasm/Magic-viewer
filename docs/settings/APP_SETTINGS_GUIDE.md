# 🎛️ Application Settings Guide

## Overview

Magic Viewer now includes a comprehensive **settings system** that allows you to customize the entire application, including the DICOM database location, UI preferences, and more.

**Settings stored in:** `~/.magic_viewer/config.json`

## Quick Start

### 1. Open Settings

Click the **⚙️ Settings** button in the top-right corner of the app.

### 2. Configure Database Location

Go to the **Database** tab and click **Browse...** to choose where to store DICOM files.

**Default location:** `~/Documents/MagicViewer_DICOM_DB`

### 3. Save Settings

Click **Save Settings** to apply changes. Settings persist across app restarts.

## Settings Tabs

### 📁 Database Tab

Control where and how DICOM data is stored.

| Setting | Default | Description |
|---------|---------|-------------|
| **DICOM Database Location** | `~/Documents/MagicViewer_DICOM_DB` | Folder where imported DICOM series are cached |
| **Max Cache Size** | 1000 MB | Maximum database size before cleanup |
| **Auto-scan on startup** | OFF | Auto-discover DICOM folders when app launches |

### 🎨 UI Tab

Customize the user interface and window appearance.

| Setting | Default | Description |
|---------|---------|-------------|
| **Theme** | Dark | Color scheme (Dark or Light) |
| **Window Size** | 1400x900 | Initial window dimensions |
| **Start maximized** | ON | Maximize window on launch |
| **Show series info** | ON | Display DICOM series metadata |
| **Show file info** | ON | Display DICOM file details |

### ⚡ Advanced Tab

Fine-tune performance and persistence options.

| Setting | Default | Description |
|---------|---------|-------------|
| **Enable volume persistence** | ON | Save/restore volume library |
| **Auto-load last volume** | ON | Restore last viewed volume on startup |

## Default Values

```json
{
  "dicom_database_path": "~/Documents/MagicViewer_DICOM_DB",
  "last_import_folder": "~/Desktop",
  "window_width": 1400,
  "window_height": 900,
  "window_maximized": true,
  "theme": "dark",
  "auto_import_on_startup": false,
  "auto_load_last_volume": true,
  "max_cache_size_mb": 1000,
  "show_series_info": true,
  "show_file_info": true,
  "enable_volume_persistence": true,
  "volume_persistence_file": "~/.magic_viewer_library.json"
}
```

## Using Settings in Code

### Get the Settings Instance

```python
from magic_viewer.app_settings import AppSettings

settings = AppSettings.get_instance()
```

### Get Database Path

```python
db_path = settings.get_dicom_database_path()
# Returns: /Users/Username/Documents/MagicViewer_DICOM_DB
```

### Get Theme

```python
theme = settings.get_theme()  # "dark" or "light"
```

### Set Custom Values

```python
settings.set("custom_key", "custom_value")
settings.set_dicom_database_path(Path.home() / "custom_dicom_folder")
```

### Save to File

```python
if settings.save():
    print("Settings saved successfully")
else:
    print("Failed to save settings")
```

### Get All Settings

```python
all_settings = settings.get_all_settings()
for key, value in all_settings.items():
    print(f"{key}: {value}")
```

### Reset to Defaults

```python
settings.reset_to_defaults()
settings.save()
```

## Configuration File Location

**File:** `~/.magic_viewer/config.json`

**Directory structure:**
```
~/.magic_viewer/
├── config.json                    # Main configuration file
└── ../MagicViewer_DICOM_DB/      # Default DICOM database
    ├── index.json                 # Series index
    └── series/                    # Cached DICOM series
```

## Common Tasks

### Change Database Location

1. Click ⚙️ **Settings**
2. Go to **Database** tab
3. Click **Browse...**
4. Select new folder
5. Click **Save Settings**

### Maximize Window on Startup

1. Click ⚙️ **Settings**
2. Go to **UI** tab
3. Check **Start maximized**
4. Click **Save Settings**

### Change to Light Theme

1. Click ⚙️ **Settings**
2. Go to **UI** tab
3. Set **Theme** to "Light"
4. Click **Save Settings**

### Reset All Settings

1. Click ⚙️ **Settings**
2. Click **Reset to Defaults**
3. Confirm the prompt
4. Click **Save Settings**

### Open Database Folder

1. Click ⚙️ **Settings**
2. Go to **Advanced** tab
3. Click **Open Database Folder**

Browser opens directly to your DICOM database folder!

## API Reference

### AppSettings Class

```python
class AppSettings:
    # Get singleton instance
    @staticmethod
    get_instance() -> AppSettings
    
    # Get/Set values
    def get(key: str, default=None) -> Any
    def set(key: str, value: Any) -> None
    
    # Convenience methods
    def get_dicom_database_path() -> Path
    def set_dicom_database_path(path: Path) -> None
    
    def get_window_geometry() -> (width, height, maximized)
    def set_window_geometry(width, height, maximized) -> None
    
    def get_theme() -> str
    def set_theme(theme: str) -> None
    
    def get_volume_persistence_file() -> Path
    def get_last_import_folder() -> Path
    def set_last_import_folder(path: Path) -> None
    
    # File operations
    def save() -> bool
    def create_default_folders() -> bool
    
    # Validation
    def validate_database_path(path: Path) -> (bool, message)
    
    # Reset
    def reset_to_defaults() -> None
    def get_all_settings() -> Dict
```

### Convenience Functions

```python
from magic_viewer.app_settings import (
    get_settings,           # Get settings instance
    save_settings,          # Save to file
    get_dicom_database_path,  # Get DB path
    get_theme               # Get theme
)
```

## Environment Variables

Settings are stored in JSON, but you can override them with environment variables:

```bash
export MAGIC_VIEWER_DB_PATH=/custom/path/to/db
export MAGIC_VIEWER_THEME=light
```

## Troubleshooting

### Settings Not Saving

**Error:** "Failed to save settings"

**Solution:**
1. Check that `~/.magic_viewer/` folder is writable
2. Try resetting to defaults
3. Restart the application

### Database Path Not Changing

**Issue:** New database path doesn't take effect

**Solution:**
1. Verify path is writable in the settings dialog
2. Click "Save Settings" again
3. Restart app to fully apply change

### Can't Access Settings Dialog

**Issue:** Settings button not working

**Solution:**
1. Try restarting the application
2. Check for error messages in terminal
3. Try resetting settings file: `rm ~/.magic_viewer/config.json`

## Examples

### Automatically Use Documents Folder

```python
from magic_viewer.app_settings import AppSettings
from pathlib import Path

settings = AppSettings.get_instance()
docs_folder = Path.home() / "Documents" / "MyDICOMDatabase"
settings.set_dicom_database_path(docs_folder)
settings.save()
```

### Customize for Team

```python
# Shared team database location
settings.set_dicom_database_path(
    Path("/Volumes/TeamServer/MedicalImaging/DICOM_DB")
)
settings.set("max_cache_size_mb", 5000)  # Larger cache for team
settings.save()
```

### Programmatic Configuration

```python
from magic_viewer.app_settings import AppSettings

def setup_custom_configuration():
    settings = AppSettings.get_instance()
    
    # Configure for specific workflow
    settings.set_dicom_database_path(Path.home() / "Clinical" / "DICOM")
    settings.set_window_geometry(1920, 1080, True)
    settings.set("theme", "dark")
    settings.set("max_cache_size_mb", 2000)
    settings.set("auto_load_last_volume", True)
    
    return settings.save()

if __name__ == "__main__":
    if setup_custom_configuration():
        print("✓ Configuration applied")
    else:
        print("✗ Configuration failed")
```

## Advanced

### Settings Singleton Pattern

Settings uses a singleton pattern - only one instance exists per app session:

```python
# Both return the same instance
settings1 = AppSettings.get_instance()
settings2 = AppSettings()
assert settings1 is settings2  # True
```

### Default Merging

When loading, new settings are automatically merged with defaults. This allows app updates to add new settings without breaking existing configs.

### Path Expansion

All paths automatically expand `~` to home directory:

```python
settings.set_dicom_database_path(Path("~/CustomDB"))
# Stored as: /Users/Username/CustomDB
```

## Integration with DICOM Database

The settings system integrates seamlessly with the DICOM database:

```python
from magic_viewer.app_settings import AppSettings
from magic_viewer.dicom_database import DICOMDatabase

settings = AppSettings.get_instance()

# Database automatically uses configured path
db = DICOMDatabase()  # Uses path from settings
# Equivalent to: DICOMDatabase(settings.get_dicom_database_path())
```

---

**Status:** ✅ Settings system fully implemented and tested
