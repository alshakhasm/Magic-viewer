# PyVista Clipping Plane Example
# SOURCE: PyVista Documentation (https://docs.pyvista.org)
# PURPOSE: Learn how to implement interactive clipping planes
# ADAPTED FOR: Magic Viewer clipping tool

import pyvista as pv
import numpy as np


class PyVistaClippingExample:
    """
    Reference implementation of PyVista clipping planes.
    Study this to understand how to implement clipping in Magic Viewer.
    """
    
    @staticmethod
    def basic_clipping_example():
        """Basic plane clipping example"""
        # Create a mesh
        mesh = pv.Sphere()
        
        # Define clipping plane (normal vector + origin point)
        origin = [0, 0, 0]
        normal = [0, 0, 1]
        
        # Clip the mesh
        clipped = mesh.clip(origin, normal)
        
        return mesh, clipped
    
    @staticmethod
    def box_clipping_example():
        """Box clipping example"""
        mesh = pv.Sphere()
        
        # Define box bounds (xmin, xmax, ymin, ymax, zmin, zmax)
        bounds = [-0.5, 0.5, -0.5, 0.5, -0.5, 0.5]
        
        # Clip with box
        clipped = mesh.clip_box(bounds)
        
        return mesh, clipped
    
    @staticmethod
    def multiple_plane_clipping():
        """Clip with multiple planes"""
        mesh = pv.Sphere()
        
        # Create clipping planes
        planes = [
            (0, 0, 0, [0, 0, 1]),   # XY plane
            (0, 0, 0, [1, 0, 0]),   # YZ plane
            (0, 0, 0, [0, 1, 0]),   # XZ plane
        ]
        
        # Apply sequential clipping
        result = mesh
        for origin, normal in planes:
            result = result.clip(origin, normal)
        
        return result
    
    @staticmethod
    def interactive_clipping_class():
        """
        Interactive clipping class template for Magic Viewer
        
        This shows the structure for implementing in clipping.py
        """
        
        class InteractiveClipper:
            def __init__(self, mesh):
                self.mesh = mesh
                self.clipped_mesh = mesh.copy()
                self.active_clips = []
            
            def add_plane(self, origin, normal):
                """Add a clipping plane"""
                self.active_clips.append({
                    'origin': origin,
                    'normal': normal,
                    'enabled': True
                })
                self._update_clipped_mesh()
            
            def remove_plane(self, index):
                """Remove a clipping plane"""
                if 0 <= index < len(self.active_clips):
                    self.active_clips.pop(index)
                    self._update_clipped_mesh()
            
            def toggle_plane(self, index):
                """Enable/disable a clipping plane"""
                if 0 <= index < len(self.active_clips):
                    self.active_clips[index]['enabled'] = \
                        not self.active_clips[index]['enabled']
                    self._update_clipped_mesh()
            
            def _update_clipped_mesh(self):
                """Recompute clipped mesh after changes"""
                result = self.mesh.copy()
                
                for clip in self.active_clips:
                    if clip['enabled']:
                        result = result.clip(
                            clip['origin'],
                            clip['normal']
                        )
                
                self.clipped_mesh = result
            
            def get_clipped_mesh(self):
                """Return current clipped mesh"""
                return self.clipped_mesh
        
        return InteractiveClipper


# LEARNING NOTES:
"""
KEY CONCEPTS:

1. Basic Clipping
   - mesh.clip(origin, normal) clips with single plane
   - Returns clipped portion

2. Box Clipping
   - mesh.clip_box(bounds) clips to bounding box
   - Useful for rectangular regions

3. Multiple Clipping
   - Can apply sequential clipping
   - Each clip returns new mesh
   - Can chain operations

4. Interactive Pattern
   - Store clip definitions
   - Update on changes
   - Cache clipped result for performance

ADAPTATION STEPS FOR MAGIC VIEWER:

1. Create ClippingTool class in clipping.py
2. Use PyVista clip methods internally
3. Implement add/remove/toggle planes
4. Update viewer when planes change
5. Provide UI controls for plane manipulation
"""


# EXAMPLES:

if __name__ == "__main__":
    # Example usage
    ex = PyVistaClippingExample()
    
    # Basic clipping
    mesh, clipped = ex.basic_clipping_example()
    print("Basic clipping completed")
    
    # Box clipping
    mesh, clipped = ex.box_clipping_example()
    print("Box clipping completed")
    
    # Multiple planes
    result = ex.multiple_plane_clipping()
    print("Multiple plane clipping completed")
    
    # Interactive usage
    Clipper = ex.interactive_clipping_class()
    clipper = Clipper(mesh)
    
    clipper.add_plane([0, 0, 0], [0, 0, 1])
    print("Plane added")
    
    clipped = clipper.get_clipped_mesh()
    print("Clipped mesh:", clipped)
