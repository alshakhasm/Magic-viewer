# 🎛️ Settings Quick Reference

## Opening Settings

Click **⚙️ Settings** in top-right corner of Magic Viewer

## Key Locations

| Item | Location |
|------|----------|
| **Config File** | `~/.magic_viewer/config.json` |
| **Database (Default)** | `~/Documents/MagicViewer_DICOM_DB` |
| **Config Folder** | `~/.magic_viewer/` |

## Main Settings

### Database Settings
- **Database Location**: Where DICOM files are stored
- **Max Cache Size**: Maximum database size (default: 1000 MB)
- **Auto-scan**: Auto-discover DICOM on startup

### UI Settings
- **Theme**: Dark (default) or Light
- **Window Size**: Initial dimensions (default: 1400x900)
- **Start Maximized**: Launch window fullscreen
- **Show Info**: Display series/file information

### Advanced Settings
- **Volume Persistence**: Save/restore volumes across sessions
- **Auto-load Last**: Restore previously viewed volume

## Quick Actions

| Action | Steps |
|--------|-------|
| **Change DB Folder** | Settings → Database → Browse... → Select Folder → Save |
| **Reset All** | Settings → Reset to Defaults → Confirm → Save |
| **Open DB Folder** | Settings → Advanced → Open Database Folder |
| **Open Config** | Settings → Advanced → Open Config Folder |
| **Change Theme** | Settings → UI → Theme → Dark/Light → Save |
| **Maximize on Start** | Settings → UI → Check "Start maximized" → Save |

## Code Usage

```python
# Get settings
from magic_viewer.app_settings import AppSettings
settings = AppSettings.get_instance()

# Get values
db_path = settings.get_dicom_database_path()
theme = settings.get_theme()

# Set values
settings.set_dicom_database_path(Path.home() / "MyDB")
settings.set("custom_key", "value")

# Save
settings.save()

# Reset
settings.reset_to_defaults()
```

## Default Paths

```
~/.magic_viewer/config.json              ← Configuration file
~/Documents/MagicViewer_DICOM_DB/        ← Default DICOM database
~/.magic_viewer_library.json             ← Volume persistence
```

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Settings not saving | Check folder permissions, try reset |
| Can't find settings button | Restart app, check top-right corner |
| Database not changing | Verify path is writable, restart app |
| Files in wrong folder | Check database location in settings |

## Settings File Format

```json
{
  "dicom_database_path": "~/Documents/MagicViewer_DICOM_DB",
  "theme": "dark",
  "window_width": 1400,
  "window_height": 900,
  "window_maximized": true,
  "max_cache_size_mb": 1000,
  "auto_load_last_volume": true,
  "enable_volume_persistence": true
}
```

---

**See:** `APP_SETTINGS_GUIDE.md` for full documentation
