# 🚀 Magic Viewer - App Launcher & Process Management Guide

## Quick Start Commands

### Using Python Process Manager (Recommended)

```bash
# Kill all running instances
python process_manager.py kill

# Launch main UI
python process_manager.py launch-ui

# Launch DICOM Viewer
python process_manager.py launch-dicom
```

### Using Shell Scripts

```bash
# Kill all instances
bash kill_app.sh

# Launch main UI  
bash run_ui.sh

# Launch DICOM Viewer
bash run_dicom.sh
```

### Direct Python (Manual Kill Required)

```bash
# Terminal 1: Launch app
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
source .venv/bin/activate
python test_ui.py                # Main UI
# OR
python test_dicom_viewer.py      # DICOM Viewer

# Terminal 2: Kill when done
killall -9 python
```

---

## Killing the App

### Method 1: Use killall (Fastest)
```bash
killall -9 python
```

### Method 2: Use Process Manager
```bash
python process_manager.py kill
```

### Method 3: Use Kill Script
```bash
bash kill_app.sh
```

### Method 4: Manual in Terminal
- **macOS/Linux**: Press `Ctrl+C` in the terminal where app is running
- **Or**: Close the app window directly

---

## Process Management from Python

```python
from process_manager import ProcessManager

# Kill all instances
ProcessManager.kill_all()

# Launch an app
ProcessManager.launch("test_dicom_viewer.py")
```

---

## Available Test Scripts

| Script | Purpose | Launch Command |
|--------|---------|-----------------|
| `test_ui.py` | General UI | `python test_ui.py` |
| `test_dicom_viewer.py` | DICOM Viewer | `python test_dicom_viewer.py` |
| `test_modern.py` | Modern UI | `python test_modern.py` (if exists) |

---

## Troubleshooting

### App won't quit with Ctrl+C
```bash
# Use this to force kill
killall -9 python

# Or find the process ID and kill it
ps aux | grep python
kill -9 <PID>
```

### Multiple instances running
```bash
# See all Python processes
ps aux | grep python

# Kill specific one
kill -9 <PID>

# Or kill all
killall -9 python
```

### Process Manager not finding processes
```bash
# Verify processes are running
pgrep -f "test_dicom_viewer.py"

# Manual kill with exact pattern
pkill -f "test_dicom_viewer.py"
```

---

## Best Workflow

1. **Start new session:**
   ```bash
   python process_manager.py launch-dicom
   ```

2. **Make changes to code** (app is running in background)

3. **Test changes:**
   ```bash
   # In another terminal, kill and relaunch
   python process_manager.py launch-dicom
   ```

4. **When done:**
   ```bash
   python process_manager.py kill
   ```

---

## Tips

✅ Always use `process_manager.py` for clean restarts
✅ Use `killall -9 python` if process manager fails
✅ Close app window manually if commands don't work
✅ Check `ps aux | grep python` to verify processes
✅ Use separate terminals for app and development

---

## Environment Setup

Make sure you're in the project directory:
```bash
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
source .venv/bin/activate
```

Then use any of the above commands.
