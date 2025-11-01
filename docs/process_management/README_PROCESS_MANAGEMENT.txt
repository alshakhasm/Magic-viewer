╔════════════════════════════════════════════════════════════════════════════╗
║                  MAGIC VIEWER - PROCESS MANAGEMENT GUIDE                  ║
║                        Kill & Launch App Reliably                         ║
╚════════════════════════════════════════════════════════════════════════════╝

🎯 PROBLEM SOLVED
─────────────────────────────────────────────────────────────────────────────
✅ pkill not working? Use killall instead!
✅ Multiple instances? Kill all with one command!
✅ Need quick restart? Use shell functions!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚡ FASTEST METHOD (No Setup Needed)
─────────────────────────────────────────────────────────────────────────────

  $ killall -9 python          ← Kill all instances
  
  $ cd "/Users/Mohammad/Documents/app development folder /Magic viewer"
  $ source .venv/bin/activate
  $ python test_dicom_viewer.py

✅ This works! Use this if nothing else works.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎨 EASIEST METHOD (One-Time Setup)
─────────────────────────────────────────────────────────────────────────────

  SETUP (do this once):
  $ echo 'source "/Users/Mohammad/Documents/app development folder /Magic viewer/magic_viewer_functions.sh"' >> ~/.zshrc
  $ source ~/.zshrc

  THEN USE (in any terminal):
  $ mvkill          ← Kill all instances
  $ mvdicom         ← Kill + Launch DICOM Viewer
  $ mvui            ← Kill + Launch Main UI
  $ mvrestart       ← Quick restart

✅ Super convenient! Recommended for daily use.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🐍 PYTHON METHOD (For Scripts)
─────────────────────────────────────────────────────────────────────────────

  $ python process_manager.py kill            ← Kill all
  $ python process_manager.py launch-dicom    ← Launch DICOM Viewer
  $ python process_manager.py launch-ui       ← Launch Main UI

✅ Good for automation and scripts.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 ALL AVAILABLE COMMANDS
─────────────────────────────────────────────────────────────────────────────

KILL ALL:
  $ killall -9 python                    ← Direct (fastest)
  $ mvkill                               ← After setup
  $ python process_manager.py kill       ← Python
  $ bash kill_app.sh                     ← Bash script

LAUNCH DICOM VIEWER:
  $ mvdicom                              ← After setup (recommended)
  $ python test_dicom_viewer.py         ← Direct
  $ bash run_dicom.sh                    ← Bash script

LAUNCH MAIN UI:
  $ mvui                                 ← After setup (recommended)
  $ python test_ui.py                   ← Direct
  $ bash run_ui.sh                       ← Bash script

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🆘 TROUBLESHOOTING
─────────────────────────────────────────────────────────────────────────────

Problem: App won't quit
Solution: $ killall -9 python

Problem: Multiple instances running
Solution: $ killall -9 python
          $ sleep 1
          $ killall -9 python

Problem: Can't find process
Solution: $ ps aux | grep python    ← See what's running
          $ kill -9 <PID>          ← Kill specific one

Problem: mvkill command not found
Solution: $ source "/Users/Mohammad/Documents/app development folder /Magic viewer/magic_viewer_functions.sh"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 DOCUMENTATION FILES
─────────────────────────────────────────────────────────────────────────────

Quick Commands:          QUICK_REFERENCE.md
Detailed Guide:          LAUNCHER_GUIDE.md
Setup Instructions:      PROCESS_MANAGEMENT_SETUP.md
Full Solution:           PROCESS_MANAGEMENT_SOLUTION.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ MY RECOMMENDATION
─────────────────────────────────────────────────────────────────────────────

For daily development:
  1. Setup once: Add functions to ~/.zshrc
  2. Then use: mvkill, mvdicom, mvui

For quick one-offs:
  1. Just type: killall -9 python
  2. Then: python test_dicom_viewer.py

✨ Simple. Reliable. Works every time.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

�� READY? Pick your method and start using it!

Questions? See the documentation files above.

