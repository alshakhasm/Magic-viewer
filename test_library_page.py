"""
Test launcher for Library Page
"""

import sys
from PySide6.QtWidgets import QApplication
from magic_viewer.ui_library_page import LibraryPage


if __name__ == "__main__":
    app = QApplication(sys.argv)
    library_page = LibraryPage()
    library_page.show()
    
    # Connect signals for testing
    library_page.file_selected.connect(lambda path: print(f"File selected: {path}"))
    library_page.series_loaded.connect(lambda info: print(f"File loaded: {info['path']}"))
    
    # Start with refresh
    library_page.refresh_library()
    
    sys.exit(app.exec())
