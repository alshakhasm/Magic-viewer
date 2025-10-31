#!/usr/bin/env python3
"""
Magic Viewer - App Manager with PID File
Radical solution: Track PID and kill cleanly
"""

import os
import sys
import json
from pathlib import Path

PROJECT_DIR = Path("/Users/Mohammad/Documents/app development folder /Magic viewer")
PID_FILE = PROJECT_DIR / ".app_pid"
LOCK_FILE = PROJECT_DIR / ".app_lock"

def save_pid(pid):
    """Save app PID to file"""
    try:
        with open(PID_FILE, 'w') as f:
            f.write(str(pid))
        print(f"✅ PID saved: {pid}")
    except Exception as e:
        print(f"⚠️ Could not save PID: {e}")

def get_saved_pid():
    """Get saved PID from file"""
    try:
        if PID_FILE.exists():
            with open(PID_FILE, 'r') as f:
                pid_str = f.read().strip()
                if pid_str.isdigit():
                    return int(pid_str)
    except:
        pass
    return None

def kill_by_saved_pid():
    """Kill app using saved PID"""
    pid = get_saved_pid()
    if not pid:
        print("❌ No saved PID found")
        return False
    
    print(f"🔴 Killing process {pid}...")
    try:
        os.kill(pid, 9)
        PID_FILE.unlink(missing_ok=True)
        print(f"✅ Process {pid} killed")
        return True
    except ProcessLookupError:
        print(f"✅ Process {pid} already dead")
        PID_FILE.unlink(missing_ok=True)
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def cleanup():
    """Clean up PID file on exit"""
    try:
        PID_FILE.unlink(missing_ok=True)
        LOCK_FILE.unlink(missing_ok=True)
    except:
        pass

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "kill":
        kill_by_saved_pid()
    else:
        print(f"PID saved to: {PID_FILE}")
        print(f"To kill: python {__file__} kill")
