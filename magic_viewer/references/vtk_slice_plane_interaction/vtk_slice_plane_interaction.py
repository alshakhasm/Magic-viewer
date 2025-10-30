"""
VTK Slice Plane Interaction - Reference Implementation
═══════════════════════════════════════════════════════════════════════════════

Create interactive slice planes in 3D VTK rendering. Study this to understand
how slice nodes work in Magic Viewer.

This example shows:
  ✓ Basic slice plane creation
  ✓ Interactive plane manipulation
  ✓ Multiple slice planes
  ✓ Extracting slice data
  ✓ Integration patterns

SOURCE: Adapted from VTK documentation and 3D Slicer patterns
PURPOSE: Learn slice plane interaction for slice_nodes.py implementation
LICENSE: MIT (Free to use and modify)

═══════════════════════════════════════════════════════════════════════════════
"""

import numpy as np
import vtk
from vtk.util import numpy_support

# ─────────────────────────────────────────────────────────────────────────────
# PART 1: BASIC SLICE PLANE
# ─────────────────────────────────────────────────────────────────────────────

class BasicSlicePlane:
    """
    Simple slice plane that cuts through 3D data.
    
    LEARNING POINTS:
    • vtkPlane defines cutting geometry
    • vtkCutter extracts slice from volume
    • vtkPolyDataMapper displays result
    """
    
    def __init__(self, image_data):
        """
        Initialize with image data to slice.
        
        Args:
            image_data: vtkImageData volume to slice
        """
        self.image_data = image_data
        self.plane = vtk.vtkPlane()
        self.cutter = vtk.vtkCutter()
        self.mapper = vtk.vtkPolyDataMapper()
        self.actor = vtk.vtkActor()
        
        self._setup()
    
    def _setup(self):
        """Setup the cutting pipeline."""
        # Default: horizontal slice through middle
        center = self.image_data.GetCenter()
        self.plane.SetOrigin(center[0], center[1], center[2])
        self.plane.SetNormal(0, 0, 1)  # Z-axis normal
        
        # Connect pipeline
        self.cutter.SetInputData(self.image_data)
        self.cutter.SetCutFunction(self.plane)
        self.cutter.Update()
        
        self.mapper.SetInputConnection(self.cutter.GetOutputPort())
        self.actor.SetMapper(self.mapper)
    
    def set_position(self, x, y, z):
        """Move slice plane to new position."""
        self.plane.SetOrigin(x, y, z)
        self.cutter.Update()
    
    def set_normal(self, nx, ny, nz):
        """Change slice plane orientation."""
        # Normalize the normal vector
        normal = np.array([nx, ny, nz])
        normal = normal / np.linalg.norm(normal)
        self.plane.SetNormal(normal[0], normal[1], normal[2])
        self.cutter.Update()
    
    def get_slice_data(self):
        """Extract the slice as polydata."""
        return self.cutter.GetOutput()
    
    def get_actor(self):
        """Return actor for rendering."""
        return self.actor


# ─────────────────────────────────────────────────────────────────────────────
# PART 2: INTERACTIVE SLICE PLANE
# ─────────────────────────────────────────────────────────────────────────────

class InteractiveSlicePlane:
    """
    Slice plane that can be dragged and rotated interactively.
    
    LEARNING POINTS:
    • vtkWidgetRepresentation shows manipulator
    • Interaction events update plane
    • Real-time slice updates
    • Integration with mouse events
    
    MAGIC VIEWER ADAPTATION:
    This is how slice_nodes.py will work - each node can be dragged
    to change position while volume slices in real-time.
    """
    
    def __init__(self, image_data, renderer):
        """
        Initialize interactive slice.
        
        Args:
            image_data: vtkImageData to slice
            renderer: vtkRenderer for display
        """
        self.image_data = image_data
        self.renderer = renderer
        self.slice_plane = BasicSlicePlane(image_data)
        
        # Plane widget for interaction
        self.plane_widget = vtk.vtkPlaneWidget()
        self.setup_widget()
    
    def setup_widget(self):
        """Setup plane widget for interaction."""
        self.plane_widget.SetInputData(self.image_data)
        self.plane_widget.SetPlaceFactor(1.0)
        self.plane_widget.PlaceWidget()
        self.plane_widget.SetResolution(4)
        
        # Color the widget
        self.plane_widget.GetPlaneProperty().SetColor(0.5, 0.5, 0.5)
        self.plane_widget.GetSelectedPlaneProperty().SetColor(1, 0, 0)
    
    def enable_interaction(self, render_window_interactor):
        """Enable widget interaction."""
        self.plane_widget.SetInteractor(render_window_interactor)
        self.plane_widget.On()
        
        # Connect to update events
        self.plane_widget.AddObserver('InteractionEvent', self.on_plane_moved)
    
    def on_plane_moved(self, obj, event):
        """Called when plane is moved by user."""
        # Get plane position and normal from widget
        normal = np.array(self.plane_widget.GetNormal())
        origin = np.array(self.plane_widget.GetOrigin())
        
        # Update slice plane
        self.slice_plane.set_position(origin[0], origin[1], origin[2])
        self.slice_plane.set_normal(normal[0], normal[1], normal[2])
    
    def get_actor(self):
        """Return slice actor for rendering."""
        return self.slice_plane.get_actor()
    
    def get_plane_widget(self):
        """Return plane widget."""
        return self.plane_widget


# ─────────────────────────────────────────────────────────────────────────────
# PART 3: MULTIPLE SLICE PLANES
# ─────────────────────────────────────────────────────────────────────────────

class MultiSlicePlanes:
    """
    Multiple orthogonal slice planes (like Slicer's Red/Yellow/Green views).
    
    LEARNING POINTS:
    • XY plane (looking down Z)
    • XZ plane (looking down Y)
    • YZ plane (looking down X)
    • Multiple planes update together
    
    MAGIC VIEWER USAGE:
    The slice_nodes.py module will support multiple named slices
    that each show different planes through the volume.
    """
    
    def __init__(self, image_data):
        """Initialize three orthogonal slices."""
        self.image_data = image_data
        self.slices = {}
        
        self._create_slices()
    
    def _create_slices(self):
        """Create three orthogonal slices."""
        center = self.image_data.GetCenter()
        
        # XY slice (Z is perpendicular, normal pointing Z)
        self.slices['xy'] = BasicSlicePlane(self.image_data)
        self.slices['xy'].set_position(center[0], center[1], center[2])
        self.slices['xy'].set_normal(0, 0, 1)
        self.slices['xy'].get_actor().GetProperty().SetColor(1, 0, 0)  # Red
        
        # XZ slice (Y is perpendicular, normal pointing Y)
        self.slices['xz'] = BasicSlicePlane(self.image_data)
        self.slices['xz'].set_position(center[0], center[1], center[2])
        self.slices['xz'].set_normal(0, 1, 0)
        self.slices['xz'].get_actor().GetProperty().SetColor(0, 1, 0)  # Green
        
        # YZ slice (X is perpendicular, normal pointing X)
        self.slices['yz'] = BasicSlicePlane(self.image_data)
        self.slices['yz'].set_position(center[0], center[1], center[2])
        self.slices['yz'].set_normal(1, 0, 0)
        self.slices['yz'].get_actor().GetProperty().SetColor(0, 0, 1)  # Blue
    
    def move_xy_plane(self, z_position):
        """Move XY slice along Z axis."""
        center = self.image_data.GetCenter()
        self.slices['xy'].set_position(center[0], center[1], z_position)
    
    def move_xz_plane(self, y_position):
        """Move XZ slice along Y axis."""
        center = self.image_data.GetCenter()
        self.slices['xz'].set_position(center[0], y_position, center[2])
    
    def move_yz_plane(self, x_position):
        """Move YZ slice along X axis."""
        center = self.image_data.GetCenter()
        self.slices['yz'].set_position(x_position, center[1], center[2])
    
    def get_actors(self):
        """Return all slice actors."""
        return [s.get_actor() for s in self.slices.values()]


# ─────────────────────────────────────────────────────────────────────────────
# PART 4: SLICE NODE CLASS (For Magic Viewer)
# ─────────────────────────────────────────────────────────────────────────────

class SliceNode:
    """
    Bookmark for a specific slice position and orientation.
    
    MAGIC VIEWER PATTERN:
    This is what slice_nodes.py needs - each node saves:
    • Position (x, y, z)
    • Normal (nx, ny, nz)
    • Name (descriptive label)
    • Creation time
    • Visibility
    
    USAGE IN MAGIC VIEWER:
    User can create slice node → it saves current slice → later click to restore
    """
    
    def __init__(self, name, position, normal):
        """
        Create a slice node bookmark.
        
        Args:
            name: Human-readable name
            position: (x, y, z) center of slice
            normal: (nx, ny, nz) plane normal
        """
        self.name = name
        self.position = np.array(position)
        self.normal = np.array(normal) / np.linalg.norm(normal)  # Normalize
        self.visible = True
        self.timestamp = np.datetime64('now')
    
    def to_dict(self):
        """Save node state to dict (for JSON serialization)."""
        return {
            'name': self.name,
            'position': self.position.tolist(),
            'normal': self.normal.tolist(),
            'visible': self.visible,
            'timestamp': str(self.timestamp)
        }
    
    @classmethod
    def from_dict(cls, data):
        """Load node state from dict."""
        node = cls(
            data['name'],
            data['position'],
            data['normal']
        )
        node.visible = data.get('visible', True)
        return node
    
    def __repr__(self):
        return (f"SliceNode(name={self.name!r}, "
                f"pos={self.position}, norm={self.normal})")


# ─────────────────────────────────────────────────────────────────────────────
# PART 5: MINIMAL EXAMPLE APPLICATION
# ─────────────────────────────────────────────────────────────────────────────

def create_sample_volume():
    """Create a sample vtkImageData for testing."""
    source = vtk.vtkImageData()
    source.SetDimensions(100, 100, 100)
    source.SetSpacing(1.0, 1.0, 1.0)
    source.SetOrigin(-50, -50, -50)
    
    # Create a simple gradient
    scalars = vtk.vtkFloatArray()
    scalars.SetNumberOfComponents(1)
    scalars.SetName("Scalars")
    
    for i in range(100):
        for j in range(100):
            for k in range(100):
                # Distance from center
                val = np.sqrt(i**2 + j**2 + k**2)
                scalars.InsertNextValue(val)
    
    source.GetPointData().SetScalars(scalars)
    return source


def example_basic_slice():
    """Example: Create and manipulate a basic slice plane."""
    print("Example 1: Basic Slice Plane")
    print("─" * 50)
    
    volume = create_sample_volume()
    slice_plane = BasicSlicePlane(volume)
    
    # Move to different positions
    print("Moving slice to z=10...")
    slice_plane.set_position(0, 0, 10)
    print(f"Slice data: {slice_plane.get_slice_data()}")
    
    print("Rotating slice plane...")
    slice_plane.set_normal(1, 1, 1)
    print("Slice rotated to diagonal orientation")
    print()


def example_multiple_slices():
    """Example: Create three orthogonal slices."""
    print("Example 2: Multiple Orthogonal Slices")
    print("─" * 50)
    
    volume = create_sample_volume()
    multi = MultiSlicePlanes(volume)
    
    print(f"Created {len(multi.get_actors())} slice planes")
    print("XY (Red), XZ (Green), YZ (Blue)")
    print()


def example_slice_nodes():
    """Example: Create and save slice bookmarks."""
    print("Example 3: Slice Node Bookmarks")
    print("─" * 50)
    
    # Create bookmarks
    nodes = [
        SliceNode("Axial (Top)", position=(0, 0, 50), normal=(0, 0, 1)),
        SliceNode("Sagittal", position=(50, 0, 0), normal=(1, 0, 0)),
        SliceNode("Coronal", position=(0, 50, 0), normal=(0, 1, 0)),
    ]
    
    print("Created slice bookmarks:")
    for node in nodes:
        print(f"  • {node.name}: {node.position} with normal {node.normal}")
    
    print("\nSaving to dict format:")
    for node in nodes:
        print(f"  {node.to_dict()}")
    print()


# ─────────────────────────────────────────────────────────────────────────────
# LEARNING CHECKLIST
# ─────────────────────────────────────────────────────────────────────────────

"""
BEFORE YOU ADAPT THIS CODE:

□ Understand vtkPlane - defines a plane in 3D space
□ Understand vtkCutter - extracts slice at plane position
□ Understand vtkPolyDataMapper - renders resulting slice
□ Know how to set position (origin) and orientation (normal)
□ Know how to normalize vectors
□ Understand basic VTK rendering pipeline

MAGIC VIEWER INTEGRATION:

□ Create SliceNode class in slice_nodes.py
□ Implement SliceNodeManager with add/remove/list methods
□ Add save/load to session_state.py
□ Connect to UI buttons in ui_layout.py
□ Add "Create Slice Node" button
□ Add "Slice Nodes" panel showing bookmarks
□ Double-click bookmark to restore slice

TIPS:

✓ Test with synthetic data first
✓ Use MultiSlicePlanes to show all views
✓ Store nodes in JSON format for persistence
✓ Use timestamps to track when slices were created
✓ Show slice position in status bar

COMMON ISSUES:

✗ Normal vector not normalized → unpredictable results
✗ Position outside volume bounds → empty slice
✗ Forgot to call Update() → stale data
✗ Mapper not connected → nothing renders
"""


# ─────────────────────────────────────────────────────────────────────────────
# RUN EXAMPLES
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("VTK SLICE PLANE INTERACTION - REFERENCE")
    print("=" * 50 + "\n")
    
    example_basic_slice()
    example_multiple_slices()
    example_slice_nodes()
    
    print("=" * 50)
    print("Examples complete! Review the code and understand:")
    print("  1. How vtkPlane cuts through volume")
    print("  2. How to update slice position/orientation")
    print("  3. How to create slice bookmarks")
    print("=" * 50 + "\n")
