#!/usr/bin/env python3
"""
Force Kill Magic Viewer - Direct OS method
Most reliable way to kill the app without relying on shell commands
"""

import os
import sys
import subprocess
import time

def force_kill():
    """Force kill using direct OS methods"""
    print("🔴 Force killing Magic Viewer...")
    
    try:
        # Method 1: Use subprocess to get PIDs
        cmd = "ps aux | grep -E 'test_dicom_viewer|test_ui' | grep -v grep | awk '{print $2}'"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        pids = result.stdout.strip().split('\n')
        pids = [p for p in pids if p and p.isdigit()]
        
        if not pids:
            print("✅ No processes found")
            return 0
        
        print(f"Found PIDs: {', '.join(pids)}")
        
        # Kill each PID directly
        for pid_str in pids:
            try:
                pid = int(pid_str)
                print(f"Killing PID {pid}...", end=" ")
                os.kill(pid, 9)  # SIGKILL = 9
                print("✓")
            except Exception as e:
                print(f"✗ ({e})")
        
        time.sleep(0.5)
        
        # Verify
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        remaining = [p for p in result.stdout.strip().split('\n') if p and p.isdigit()]
        
        if remaining:
            print(f"⚠️  Still running: {len(remaining)} process(es)")
            for pid_str in remaining:
                try:
                    os.kill(int(pid_str), 9)
                except:
                    pass
        
        print("✅ Done")
        return 0
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(force_kill())
