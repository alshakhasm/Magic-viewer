"""
Magic Viewer - Professional Medical Imaging Application
Main Entry Point with Modern UI and VTK Integration

Features:
- Professional dark theme (Spec Kit design system)
- Modern sidebar with organized tool panels
- DICOM/NIfTI file loading
- 3D volume visualization with VTK
- Transfer function presets (bone, soft tissue)
- Advanced medical imaging tools
"""

import sys
import traceback
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Signal

try:
    # Import main app UI with Library Browser and Metadata Display
    from magic_viewer.ui_main_app import MagicViewerApp
    
except ImportError as e:
    print(f"⚠️ Import warning: {e}")
    print("Trying relative import...")
    try:
        from ui_main_app import MagicViewerApp
    except ImportError as e2:
        print(f"❌ Fatal import error: {e2}")
        raise


class MagicViewerApplication:
    """Main application controller"""
    
    def __init__(self):
        self.app = QApplication.instance()
        if not self.app:
            self.app = QApplication(sys.argv)
        
        # Create main app with Library Browser and DICOM Viewer
        self.window = MagicViewerApp()
        
        print("="*60)
        print("✅ Magic Viewer Started Successfully")
        print("="*60)
        print("🎨 Professional Dark Theme Applied")
        print("📂 Library Browser Ready - Browse and load DICOM files")
        print("� Auto-discovery enabled - Find all series in folders")
        print("📊 Metadata display - View all DICOM information")
        print("🔧 Features ready: Presets, Filters, Tools, Viewer")
        print("="*60)
    
    def show(self):
        """Show the main window"""
        self.window.show()
        print("🖥️  Window displayed")
    
    def run(self):
        """Run the application"""
        self.show()
        return self.app.exec()


def main():
    """Application entry point"""
    try:
        print("🚀 Launching Magic Viewer...")
        app = MagicViewerApplication()
        return app.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

