# 🎛️ Getting Started With Settings

## What You Can Do Now

✅ **Configure Database Location**
- Default: `~/Documents/MagicViewer_DICOM_DB`
- Click ⚙️ Settings → Database → Browse...
- Select ANY folder you want
- Click Save Settings
- Your DICOM files will be stored there

✅ **Customize UI**
- Dark/Light theme
- Window size
- Auto-maximize
- Show/hide information panels

✅ **Control Performance**
- Max cache size
- Auto-loading preferences
- Volume persistence

## Quick Start (30 seconds)

1. **Start Magic Viewer** (if not running)
2. **Click ⚙️ Settings** button (top-right corner)
3. **Go to Database tab**
4. **Click Browse...**
5. **Select where you want DICOM files stored**
   - Default is `~/Documents/MagicViewer_DICOM_DB`
   - You can change it to anywhere!
6. **Click Save Settings**
7. **Done!** Settings will auto-load next time

## What Gets Saved

- ✅ Your database location choice
- ✅ UI preferences
- ✅ Window size and position
- ✅ Theme selection
- ✅ All other configuration options

**File location:** `~/.magic_viewer/config.json`
(Automatically created and managed)

## Key Features

| Feature | What It Does |
|---------|------------|
| **⚙️ Settings Button** | Opens the settings dialog |
| **Database Tab** | Configure where DICOM files are stored |
| **UI Tab** | Customize appearance |
| **Advanced Tab** | Fine-tune performance |
| **Browse Button** | Select folder with file picker |
| **Reset Button** | Restore all defaults |
| **Folder Shortcuts** | Quick access to config/database folders |

## Default Values

```
Database:    ~/Documents/MagicViewer_DICOM_DB
Theme:       Dark
Window:      1400x900
Maximized:   Yes
Cache Size:  1000 MB
Persistence: Enabled
```

## Settings Persist

Once you set your preferences:
- ✅ They save to `~/.magic_viewer/config.json`
- ✅ They load automatically when you start the app
- ✅ Your DICOM files go to your chosen location
- ✅ Your UI preferences are remembered

## For Different Use Cases

### Medical Professional
- Database Location: Hospital/Clinic server path
- Theme: Dark (medical standard)
- Cache: 2000+ MB

### Research Lab
- Database Location: Shared lab storage
- Auto-load: Last volume
- Persistence: Enabled

### Teaching/Demo
- Database Location: Local storage
- Theme: Light (for projection)
- Window: Maximized

## Reset Everything

If you want to start fresh:
1. Click ⚙️ Settings
2. Click "Reset to Defaults"
3. Confirm
4. Click "Save Settings"

Everything goes back to defaults!

## Settings File

**Where:** `~/.magic_viewer/config.json`

You can:
- ✅ View the file in any text editor
- ✅ Edit it manually if needed
- ✅ Back it up
- ✅ Delete it (will recreate with defaults)

## Support

For more details, see:
- 📖 **Quick Reference:** `SETTINGS_QUICK_REFERENCE.md`
- 📚 **Full Guide:** `APP_SETTINGS_GUIDE.md`
- 🏗️ **Architecture:** `APPLICATION_SETTINGS_SYSTEM.md`
- 📋 **Navigation:** `SETTINGS_INDEX.md`

## Common Questions

**Q: Where do my DICOM files get stored?**
A: Wherever you set in Database tab (Browse button)

**Q: Can I use a network drive?**
A: Yes! Any writable location works

**Q: What if I change my mind?**
A: Click ⚙️ Settings and choose a different location

**Q: Will my files move automatically?**
A: No, but you can copy them to the new location manually

**Q: Can I go back to the default?**
A: Yes! Just set it back in settings or use Reset

## Tips

💡 **Use a folder that's easy to remember** like `~/Documents/DICOM_Files`

💡 **Backup your config** if you have a perfect setup: `cp ~/.magic_viewer/config.json ~/backup_settings.json`

💡 **Use network drives** for shared teams: `/Volumes/TeamServer/DICOM`

💡 **Organize your database** - the app will organize series inside it

## That's It!

You now have a fully configurable settings system.

**Start using it:** Click **⚙️ Settings** right now!

---

📅 **Creation Date:** October 31, 2025  
✅ **Status:** Ready to Use
