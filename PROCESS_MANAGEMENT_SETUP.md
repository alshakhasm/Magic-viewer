# 🎯 Magic Viewer - Easy Process Management Setup

## Problem Solved ✅

You mentioned that `pkill` wasn't working reliably. I've created multiple solutions:

---

## Solution 1: Use `killall` (Fastest & Most Reliable)

```bash
# Kill all running instances
killall -9 python

# Then launch new app
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
source .venv/bin/activate
python test_dicom_viewer.py
```

---

## Solution 2: Use Shell Functions (Most Convenient)

### Setup (one-time):

```bash
# Add to your ~/.bash_profile or ~/.zshrc
source "/Users/Mohammad/Documents/app development folder /Magic viewer/magic_viewer_functions.sh"
```

### Then use simple commands:

```bash
mvkill          # Kill all instances
mvdicom         # Kill all, then launch DICOM viewer
mvui            # Kill all, then launch main UI
mvrestart       # Quick restart
```

---

## Solution 3: Use Python Process Manager

```bash
# Kill all
python process_manager.py kill

# Launch
python process_manager.py launch-dicom
```

---

## Solution 4: Simple Bash Scripts

```bash
# Kill all
bash kill_app.sh

# Launch DICOM viewer
bash run_dicom.sh

# Launch main UI
bash run_ui.sh
```

---

## Which Should I Use?

| Use Case | Command |
|----------|---------|
| Quick one-off kill | `killall -9 python` |
| Regular development | Add functions to shell profile, use `mvkill` / `mvdicom` |
| Automated scripts | Use `process_manager.py` |
| Simple bash scripts | Use `kill_app.sh`, `run_dicom.sh` |

---

## Setup Instructions

### Option A: Add to Shell Profile (Recommended)

**macOS (bash):**
```bash
echo "" >> ~/.bash_profile
echo "# Magic Viewer" >> ~/.bash_profile
echo 'source "/Users/Mohammad/Documents/app development folder /Magic viewer/magic_viewer_functions.sh"' >> ~/.bash_profile
source ~/.bash_profile
```

**macOS (zsh):**
```bash
echo "" >> ~/.zshrc
echo "# Magic Viewer" >> ~/.zshrc
echo 'source "/Users/Mohammad/Documents/app development folder /Magic viewer/magic_viewer_functions.sh"' >> ~/.zshrc
source ~/.zshrc
```

### Option B: Manual Source (Quick)

Each terminal session:
```bash
source "/Users/Mohammad/Documents/app development folder /Magic viewer/magic_viewer_functions.sh"
mvdicom
```

---

## Complete Workflow

### Terminal 1 - Development
```bash
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
source .venv/bin/activate
# Edit your code here with your editor
```

### Terminal 2 - App Management
```bash
# Load functions
source magic_viewer_functions.sh

# Launch app
mvdicom

# Edit Terminal 1 files...

# Quick restart after changes
mvrestart

# When done
mvkill
```

---

## Files Created

1. **`kill_app.sh`** - Bash script to kill all instances
2. **`run_ui.sh`** - Launch main UI with auto-cleanup
3. **`run_dicom.sh`** - Launch DICOM viewer with auto-cleanup
4. **`process_manager.py`** - Python process manager utility
5. **`magic_viewer_functions.sh`** - Shell functions for easy access
6. **`LAUNCHER_GUIDE.md`** - Detailed launcher documentation

---

## Emergency Kill

If nothing works:

```bash
# Force kill everything
killall -9 python

# Or find by name
ps aux | grep "test_dicom"
kill -9 <PID>

# Or find by port (if app uses network)
lsof -i :5000  # replace 5000 with your port
kill -9 <PID>
```

---

## Pro Tips

✅ **Fastest kill method**: `killall -9 python`
✅ **Easiest workflow**: Add functions to shell profile
✅ **Automated restarts**: Use `process_manager.py` in scripts
✅ **Always check**: `ps aux | grep python` to verify
✅ **Separate terminals**: One for dev, one for app management

---

## Troubleshooting

### Functions not working
```bash
# Verify functions loaded
type mvkill

# If not found, source again
source "/Users/Mohammad/Documents/app development folder /Magic viewer/magic_viewer_functions.sh"
```

### App still running after kill
```bash
# Verify it's actually dead
ps aux | grep python

# Try more aggressive kill
killall -9 python
sleep 1
killall -9 python

# Or manually:
# Close the window directly
# Or use Activity Monitor on macOS
```

### Can't find Python process
```bash
# Check what's running
ps aux | grep python

# Check specific patterns
pgrep -f "test_dicom"

# Try direct kill
pkill -f "test_dicom_viewer.py"
```

---

## Next Steps

1. **Choose your preferred method** above
2. **If using shell functions**: Set up your shell profile
3. **Test it out**: `mvkill` then `mvdicom`
4. **Add to your workflow**: Use consistently

Enjoy seamless process management! 🚀
