#!/usr/bin/env python3
"""
Kill Magic Viewer App - Process Manager
Reliably terminates Magic Viewer processes
"""

import os
import signal
import subprocess
import sys
import time

def kill_magic_viewer():
    """Kill all Magic Viewer Python processes"""
    print("🔴 Terminating Magic Viewer processes...")
    
    # Get all Python processes
    try:
        result = subprocess.run(
            ["pgrep", "-f", "test_ui.py|test_dicom_viewer.py"],
            capture_output=True,
            text=True
        )
        
        pids = result.stdout.strip().split('\n')
        pids = [p for p in pids if p]  # Remove empty strings
        
        if not pids:
            print("✅ No Magic Viewer processes found")
            return 0
        
        print(f"Found {len(pids)} process(es): {', '.join(pids)}")
        
        # Kill each process
        for pid in pids:
            try:
                pid_int = int(pid)
                print(f"  • Killing PID {pid_int}...", end=" ")
                os.kill(pid_int, signal.SIGTERM)
                time.sleep(0.2)
                print("✓")
            except (ValueError, ProcessLookupError) as e:
                print(f"✗ ({e})")
        
        # Wait a bit for graceful shutdown
        time.sleep(1)
        
        # Force kill if still running
        result = subprocess.run(
            ["pgrep", "-f", "test_ui.py|test_dicom_viewer.py"],
            capture_output=True,
            text=True
        )
        
        remaining_pids = result.stdout.strip().split('\n')
        remaining_pids = [p for p in remaining_pids if p]
        
        if remaining_pids:
            print(f"\n⚠️  Still running: {len(remaining_pids)} process(es), force killing...")
            for pid in remaining_pids:
                try:
                    pid_int = int(pid)
                    print(f"  • Force killing PID {pid_int}...", end=" ")
                    os.kill(pid_int, signal.SIGKILL)
                    print("✓")
                except (ValueError, ProcessLookupError) as e:
                    print(f"✗ ({e})")
            time.sleep(0.5)
        
        print("\n✅ All Magic Viewer processes terminated")
        return 0
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(kill_magic_viewer())
