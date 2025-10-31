# ⚡ Magic Viewer - Quick Reference Card

## Kill & Launch - One Liners

### Kill All Instances
```bash
killall -9 python
```

### Launch DICOM Viewer (Kill Old + Launch New)
```bash
killall -9 python; sleep 1; cd "/Users/Mohammad/Documents/app development folder /Magic viewer" && source .venv/bin/activate && python test_dicom_viewer.py &
```

### Launch Main UI (Kill Old + Launch New)
```bash
killall -9 python; sleep 1; cd "/Users/Mohammad/Documents/app development folder /Magic viewer" && source .venv/bin/activate && python test_ui.py &
```

---

## Shell Functions (Easiest)

### First Time Setup
```bash
echo 'source "/Users/Mohammad/Documents/app development folder /Magic viewer/magic_viewer_functions.sh"' >> ~/.zshrc
source ~/.zshrc
```

### Then Use
```bash
mvkill          # Kill all
mvdicom         # Kill all + Launch DICOM Viewer
mvui            # Kill all + Launch Main UI
mvrestart       # Restart current (DICOM by default)
mvenv           # Just activate environment
mvdir           # Just go to directory
```

---

## Problem → Solution

| Problem | Solution |
|---------|----------|
| App won't close | `killall -9 python` |
| Multiple instances | `killall -9 python` then relaunch |
| pkill not working | Use `killall -9 python` instead |
| Can't find process | `ps aux \| grep python` |
| App freezes | Close window, then `killall -9 python` |
| Need to restart | `mvrestart` (if functions set up) |

---

## Commands Cheat Sheet

```bash
# Navigation
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
source .venv/bin/activate

# Kill
killall -9 python                    # Fastest
pkill -f "test_dicom_viewer.py"     # Specific pattern
ps aux | grep python | awk '{print $2}' | xargs kill -9  # All python

# Launch
python test_ui.py                    # Main UI
python test_dicom_viewer.py         # DICOM Viewer

# Background launch
python test_dicom_viewer.py &       # Launches in background
nohup python test_dicom_viewer.py & # Launches and keeps running

# Check processes
ps aux | grep python                 # See all python processes
pgrep -f "test_dicom"               # Find specific process
lsof -i :5000                       # Find by port
```

---

## Pro Setup (Add to ~/.zshrc or ~/.bash_profile)

```bash
# Magic Viewer Quick Commands
alias mvgo="cd '/Users/Mohammad/Documents/app development folder /Magic viewer' && source .venv/bin/activate"
alias mvkill="killall -9 python 2>/dev/null && echo '✅ Killed'"
alias mvdicom="mvkill; sleep 1; mvgo && python test_dicom_viewer.py &"
alias mvui="mvkill; sleep 1; mvgo && python test_ui.py &"
```

Then use:
```bash
mvkill    # Kill all
mvdicom   # Kill + Launch DICOM
mvui      # Kill + Launch UI
mvgo      # Just go + activate
```

---

## Best Practices

✅ Always use one of these patterns consistently
✅ `killall -9 python` is most reliable
✅ Add functions to shell profile for daily use
✅ Always verify with `ps aux | grep python`
✅ Use separate terminals for dev and app
✅ Close window manually if command doesn't work

---

## Emergency Options

1. **Terminal command**: `killall -9 python`
2. **Shell functions**: `mvkill`
3. **Python script**: `python process_manager.py kill`
4. **Bash script**: `bash kill_app.sh`
5. **Manual**: Close app window directly
6. **macOS Activity Monitor**: Search "python", select, quit

Choose your favorite and stick with it! 🚀
