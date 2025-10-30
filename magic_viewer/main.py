"""
Main entry point for Magic Viewer application
"""

from PySide6.QtWidgets import QApplication
import sys
from .ui_layout import MagicViewerUI


def main():
    """Launch Magic Viewer application"""
    app = QApplication(sys.argv)
    viewer = MagicViewerUI()
    viewer.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
