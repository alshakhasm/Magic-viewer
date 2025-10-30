"""
Core viewer functionality for volume and segmentation rendering
"""

import pyvista as pv
import numpy as np


class ViewerCore:
    """Main viewer core for VTK-based volume rendering"""

    def __init__(self):
        self.plotter = pv.Plotter()
        self.volume_data = None
        self.segmentation_data = None
        self.actors = []

    def load_volume(self, filepath):
        """Load volume from DICOM, NRRD, NII, or NII.GZ"""
        # Placeholder - will implement file loading
        pass

    def load_segmentation(self, filepath):
        """Load segmentation from STL, VTK, or SEG.NRRD"""
        # Placeholder - will implement segmentation loading
        pass

    def render(self):
        """Render current scene"""
        self.plotter.show()

    def clear(self):
        """Clear all actors from the scene"""
        self.plotter.clear()
