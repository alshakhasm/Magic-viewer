"""
File I/O operations - Export screenshots, STL, and other formats
"""

import os
from datetime import datetime


class FileIO:
    """Handle file import/export operations"""

    @staticmethod
    def export_screenshot(plotter, output_path=None):
        """Export current view as screenshot"""
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"screenshot_{timestamp}.png"
        try:
            plotter.screenshot(output_path)
            print(f"Screenshot saved: {output_path}")
            return output_path
        except Exception as e:
            print(f"Error exporting screenshot: {e}")
            return None

    @staticmethod
    def export_stl(mesh, output_path):
        """Export mesh as STL file"""
        try:
            mesh.save(output_path)
            print(f"STL saved: {output_path}")
            return output_path
        except Exception as e:
            print(f"Error exporting STL: {e}")
            return None

    @staticmethod
    def export_vtk(mesh, output_path):
        """Export mesh as VTK file"""
        try:
            mesh.save(output_path)
            print(f"VTK saved: {output_path}")
            return output_path
        except Exception as e:
            print(f"Error exporting VTK: {e}")
            return None
