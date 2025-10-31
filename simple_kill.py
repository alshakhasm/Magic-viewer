#!/usr/bin/env python3
"""
Simple Kill Script - Direct process termination
No external dependencies, pure Python solution
"""

import os
import sys
import signal
import subprocess

def kill_by_pid():
    """Kill using process ID if available"""
    try:
        # Get PIDs using ps command instead of pgrep
        result = subprocess.run(
            ["ps", "aux"],
            capture_output=True,
            text=True
        )
        
        lines = result.stdout.split('\n')
        pids_to_kill = []
        
        for line in lines:
            if 'test_dicom_viewer.py' in line or 'test_ui.py' in line:
                parts = line.split()
                if len(parts) > 1:
                    try:
                        pid = int(parts[1])
                        pids_to_kill.append(pid)
                    except ValueError:
                        continue
        
        if pids_to_kill:
            print(f"Found PIDs: {pids_to_kill}")
            for pid in pids_to_kill:
                try:
                    print(f"Killing PID {pid}...")
                    os.kill(pid, signal.SIGKILL)
                    print(f"✅ Killed PID {pid}")
                except Exception as e:
                    print(f"❌ Error killing {pid}: {e}")
            return True
        else:
            print("No processes found")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    kill_by_pid()
