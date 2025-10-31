#!/usr/bin/env python3
"""
Process Manager for Magic Viewer
Clean process termination and management
"""

import os
import sys
import signal
import subprocess
from pathlib import Path

class ProcessManager:
    """Manage Magic Viewer application processes"""
    
    @staticmethod
    def kill_all():
        """Kill all Magic Viewer instances"""
        patterns = [
            "test_ui.py",
            "test_dicom_viewer.py", 
            "test_modern.py",
            "main.py"
        ]
        
        print("🛑 Terminating all Magic Viewer instances...")
        
        for pattern in patterns:
            try:
                # Use lsof to find processes
                result = subprocess.run(
                    f"pgrep -f '{pattern}'",
                    shell=True,
                    capture_output=True,
                    text=True
                )
                
                if result.stdout:
                    pids = result.stdout.strip().split('\n')
                    for pid in pids:
                        if pid:
                            try:
                                os.kill(int(pid), signal.SIGKILL)
                                print(f"  ✓ Killed process {pid}")
                            except (OSError, ValueError):
                                pass
            except Exception as e:
                pass
        
        # Also try killall
        os.system("killall -9 python 2>/dev/null")
        
        print("✅ All instances terminated")
    
    @staticmethod
    def launch(script_name):
        """Launch an app script"""
        project_dir = Path(__file__).parent
        script_path = project_dir / script_name
        
        if not script_path.exists():
            print(f"❌ Script not found: {script_path}")
            return False
        
        print(f"🚀 Launching {script_name}...")
        
        # Activate venv and run
        venv_path = project_dir / ".venv" / "bin" / "python"
        
        try:
            subprocess.Popen(
                [str(venv_path), str(script_path)],
                cwd=str(project_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print(f"✅ {script_name} launched successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to launch: {e}")
            return False

def main():
    """CLI for process management"""
    if len(sys.argv) < 2:
        print("Magic Viewer Process Manager")
        print("\nUsage:")
        print("  python process_manager.py kill        - Kill all instances")
        print("  python process_manager.py launch-ui   - Launch main UI")
        print("  python process_manager.py launch-dicom - Launch DICOM viewer")
        return
    
    command = sys.argv[1].lower()
    
    if command == "kill":
        ProcessManager.kill_all()
    elif command == "launch-ui":
        ProcessManager.kill_all()
        ProcessManager.launch("test_ui.py")
    elif command == "launch-dicom":
        ProcessManager.kill_all()
        ProcessManager.launch("test_dicom_viewer.py")
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()
