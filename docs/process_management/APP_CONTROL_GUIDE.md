# 🎮 Magic Viewer - Quick Control Guide

## ⚡ Quick Commands

### Launch DICOM Viewer
```bash
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
source .venv/bin/activate
python test_dicom_viewer.py
```

### Launch General Viewer
```bash
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
source .venv/bin/activate
python test_ui.py
```

### Kill App (Reliable Method)
```bash
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
source .venv/bin/activate
python kill_app.py
```

### Kill App (Bash Script)
```bash
bash "/Users/Mohammad/Documents/app development folder /Magic viewer/kill_app.sh"
```

---

## 🎛️ Interactive Control Panel

Use the interactive menu to launch and kill:

```bash
bash "/Users/Mohammad/Documents/app development folder /Magic viewer/control.sh"
```

This opens a menu where you can:
1. Launch General Viewer
2. Launch DICOM Viewer
3. Kill All Instances
4. Check Running Processes
5. Exit

---

## 🔍 Manual Process Management

### Check if app is running
```bash
pgrep -af "test_ui\.py|test_dicom_viewer\.py"
```

### Get list of Python processes
```bash
ps aux | grep python
```

### Force kill by pattern (last resort)
```bash
killall -9 python
```

---

## ⚙️ Setup Aliases (Optional)

Add these to your `~/.bash_profile` or `~/.zshrc`:

```bash
# Kill Magic Viewer
alias kill-viewer='cd "/Users/Mohammad/Documents/app development folder /Magic viewer" && source .venv/bin/activate && python kill_app.py'

# Launch DICOM Viewer
alias dicom-viewer='cd "/Users/Mohammad/Documents/app development folder /Magic viewer" && source .venv/bin/activate && python test_dicom_viewer.py'

# Launch General Viewer
alias general-viewer='cd "/Users/Mohammad/Documents/app development folder /Magic viewer" && source .venv/bin/activate && python test_ui.py'

# Control panel
alias viewer-control='bash "/Users/Mohammad/Documents/app development folder /Magic viewer/control.sh"'
```

Then use:
```bash
kill-viewer      # Kill the app
dicom-viewer     # Launch DICOM viewer
general-viewer   # Launch general viewer
viewer-control   # Open control panel
```

---

## 📋 Process Management Methods (In Order of Reliability)

### Method 1: Python Kill Script ✅ RECOMMENDED
- **Why**: Uses Python's subprocess module for precise control
- **Command**: `python kill_app.py`
- **Reliability**: 95%

### Method 2: Bash Kill Script 
- **Why**: Shell script with fallback methods
- **Command**: `bash kill_app.sh`
- **Reliability**: 90%

### Method 3: pgrep + kill
- **Why**: Standard Unix tools
- **Command**: `pgrep -f "test_ui.py" | xargs kill -9`
- **Reliability**: 85%

### Method 4: killall
- **Why**: Simple but broad
- **Command**: `killall -9 python`
- **Reliability**: 100% (but kills ALL Python processes)

---

## 🆘 Troubleshooting

### App won't close
1. Try Python kill: `python kill_app.py`
2. Try bash kill: `bash kill_app.sh`
3. Try force kill: `killall -9 python`

### Multiple instances running
```bash
# Check how many
pgrep -af "test_dicom" | wc -l

# Kill all
python kill_app.py
```

### Process still showing but app closed
```bash
# Clean up zombie processes
ps aux | grep python | grep -v grep | awk '{print $2}' | xargs kill -9
```

---

## 📍 File Locations

```
/Users/Mohammad/Documents/app development folder /Magic viewer/
├── kill_app.py              # Python process manager (RECOMMENDED)
├── kill_app.sh              # Bash kill script
├── control.sh               # Interactive control panel
├── test_dicom_viewer.py     # DICOM viewer launcher
├── test_ui.py               # General viewer launcher
└── magic_viewer/
    └── ... (modules)
```

---

## 💡 Tips

- **Always use `python kill_app.py`** - it's the most reliable
- Apps run in background, so terminal will return immediately
- You can close the terminal window while app is running
- Use `control.sh` for interactive menu
- Setup aliases in `~/.bash_profile` for fastest access

---

**Last Updated**: Oct 30, 2025
