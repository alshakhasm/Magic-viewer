# Slicer Segmentation Display Nodes - Reference Guide

## Overview

This document explains how 3D Slicer handles segmentation overlays and display logic. Study this to understand best practices for displaying segmentation masks on top of volumes in Magic Viewer.

**SOURCE:** 3D Slicer Architecture Documentation
**LICENSE:** Creative Commons (Free to reference and learn)
**PURPOSE:** Learn segmentation display patterns before implementing segmentation overlay in Magic Viewer

---

## What Are Segmentation Display Nodes?

Segmentation display nodes in Slicer manage:

1. **Visibility** - Show/hide specific segments
2. **Color** - RGB color for each segment
3. **Opacity** - Transparency of overlay
4. **Representation** - 2D (slice view) vs 3D (volume view)
5. **Properties** - Outline, fill, edge visibility

---

## Slicer's Segmentation Architecture

### Core Classes

**`vtkMRMLSegmentationNode`**
- Container for all segments in a segmentation
- Each segment has: ID, name, color, geometry
- Stores multiple representations (binary labelmap, closed surface, etc.)
- Observable - notifies when changed

**`vtkMRMLSegmentationDisplayNode`**
- Controls how segmentation is displayed
- Manages color, opacity, visibility per segment
- Handles 2D and 3D display settings
- Connected to vtkMRMLSegmentationNode

**`vtkMRMLSegmentationStorageNode`**
- Handles file I/O (NIfTI, NRRD, STL, etc.)
- Serializes to disk
- Restores from saved files

### File Structure in Slicer

```
Slicer/
├── Modules/
│   └── Loadable/
│       ├── Segmentations/
│       │   ├── Logic/
│       │   │   └── vtkSlicerSegmentationsLogic.cxx
│       │   ├── MRML/
│       │   │   ├── vtkMRMLSegmentationNode.cxx
│       │   │   └── vtkMRMLSegmentationDisplayNode.cxx
│       │   ├── qMRML/
│       │   │   └── qMRMLSegmentationDisplayNodeWidget.cxx
│       │   └── Widgets/
│       │       ├── qMRMLSegmentationGeometryDialog.cxx
│       │       └── qMRMLSegmentationConversionParametersWidget.cxx
│       └── Volumes/
│           └── Widgets/
│               └── qMRMLVolumeDisplayNodeWidget.cxx
```

---

## Segment Structure

Each segment stores:

```python
class Segment:
    def __init__(self):
        self.id = "Segment_1"           # Unique identifier
        self.name = "Tumor"              # Human-readable name
        self.color = (1.0, 0.2, 0.2)    # RGB (0-1 range)
        self.opacity = 0.8              # 0-1 (0=transparent, 1=opaque)
        self.visibility = True          # Show/hide toggle
        
        # Geometry representations
        self.binary_labelmap = None     # vtkImageData (3D array)
        self.closed_surface = None      # vtkPolyData (STL-like)
        self.reference_image = None     # Reference volume for labelmap
```

---

## Display Node Configuration

### Per-Segment Settings

```python
class SegmentDisplayProperties:
    def __init__(self):
        # Basic properties
        self.color = (r, g, b)          # RGB tuple 0-1
        self.opacity = 0.8              # Transparency
        self.visibility = True          # Show/hide
        
        # 2D slice properties
        self.show_2d = True             # Show on slices
        self.outline_2d = False         # Draw outline
        self.fill_2d = True             # Fill region
        self.outline_width = 1.0        # Line thickness
        
        # 3D volume properties
        self.show_3d = True             # Show in 3D view
        self.representation_3d = 1      # 0=off, 1=surface, 2=glyph
        self.surface_smoothing = 0.5    # 0-1 smoothing level
        
        # Edge detection
        self.show_edges = False         # Highlight boundaries
        self.edge_color = (1, 1, 1)     # Edge color
        self.edge_width = 2.0           # Edge line width
```

---

## How Slicer Displays Segmentations

### Step 1: Load Segmentation File

```python
def load_segmentation(filename):
    """Load segmentation from file (NIfTI, NRRD, STL, etc.)"""
    
    # Slicer auto-detects format
    storage_node = vtkMRMLSegmentationStorageNode()
    storage_node.SetFileName(filename)
    
    seg_node = vtkMRMLSegmentationNode()
    storage_node.ReadData(seg_node)
    
    return seg_node
```

### Step 2: Create Display Node

```python
def setup_display(seg_node):
    """Create and configure display node"""
    
    display_node = vtkMRMLSegmentationDisplayNode()
    seg_node.SetAndObserveDisplayNodeID(display_node.GetID())
    
    # Configure default properties
    display_node.SetOpacity(0.7)           # 70% opaque
    display_node.SetVisibility(True)       # Show by default
    
    # Configure per-segment colors
    for segment_id in seg_node.GetSegmentIDs():
        segment = seg_node.GetSegment(segment_id)
        # Set color from segment metadata
        # or use default color palette
    
    return display_node
```

### Step 3: Render in 2D (Slice View)

```python
def render_on_slice_2d(seg_node, slice_view):
    """Display segmentation on slice views"""
    
    display_node = seg_node.GetDisplayNode()
    
    for segment_id in seg_node.GetSegmentIDs():
        # Get binary labelmap representation
        labelmap = seg_node.GetBinaryLabelmapRepresentation(segment_id)
        
        # For 2D rendering:
        # 1. Extract slice at current position
        # 2. Find contours (boundaries of segment)
        # 3. Draw filled region or outline
        # 4. Apply color and opacity
        
        segment = seg_node.GetSegment(segment_id)
        color = display_node.GetSegmentColor(segment_id)
        opacity = display_node.GetSegmentOpacity(segment_id)
        
        if display_node.GetVisibility(segment_id):
            if display_node.GetShow2D(segment_id):
                # Render contours on slice
                draw_contour(labelmap, color, opacity)
```

### Step 4: Render in 3D (Volume View)

```python
def render_in_3d(seg_node, renderer_3d):
    """Display segmentation in 3D view"""
    
    display_node = seg_node.GetDisplayNode()
    
    for segment_id in seg_node.GetSegmentIDs():
        # Get surface representation (closed surface mesh)
        surface = seg_node.GetClosedSurfaceRepresentation(segment_id)
        
        # Create mapper and actor for 3D rendering
        mapper = vtkPolyDataMapper()
        mapper.SetInputData(surface)
        
        actor = vtkActor()
        actor.SetMapper(mapper)
        
        # Apply display properties
        color = display_node.GetSegmentColor(segment_id)
        opacity = display_node.GetSegmentOpacity(segment_id)
        
        actor.GetProperty().SetColor(color[0], color[1], color[2])
        actor.GetProperty().SetOpacity(opacity)
        
        if display_node.GetVisibility(segment_id):
            if display_node.GetShow3D(segment_id):
                renderer_3d.AddViewProp(actor)
```

---

## Segment Representations

### Binary Labelmap (2D Slicing)

```python
class BinaryLabelMap:
    """3D array where each voxel = segment ID or 0"""
    
    def __init__(self, volume_shape):
        # vtkImageData with integer scalars
        # Each voxel contains segment ID
        # 0 = background (not part of any segment)
        # 1 = segment 1
        # 2 = segment 2
        # etc.
        self.data = vtkImageData()
        self.data.SetDimensions(volume_shape)
    
    def extract_segment(self, segment_id):
        """Extract single segment as binary mask"""
        # Create binary image: 1 where segment_id, 0 elsewhere
        return binary_mask
    
    def extract_contour_2d(self, segment_id, slice_index):
        """Extract contour of segment on specific slice"""
        # Get 2D slice from 3D labelmap
        # Find boundaries (where value changes)
        # Return contour points
        return contour_points
```

### Closed Surface (3D Rendering)

```python
class ClosedSurface:
    """Surface mesh representation of segment"""
    
    def __init__(self):
        # vtkPolyData (STL-like mesh)
        # Closed surface (no holes)
        # Optimized for 3D rendering
        self.mesh = vtkPolyData()
    
    def from_labelmap(binary_labelmap, segment_id):
        """Generate surface from binary labelmap"""
        # Use marching cubes algorithm
        # Input: 3D binary array
        # Output: Triangle mesh
        return closed_surface
    
    def smooth(self, smoothing_level):
        """Smooth surface mesh"""
        # Reduce noise in mesh
        # Smoothing level: 0-1
        # Higher = more smooth but slower
        pass
    
    def decimate(self, reduction_ratio):
        """Reduce polygon count"""
        # Keep only important polygons
        # Improves rendering speed
        # Reduction: 0.1-0.9
        pass
```

---

## Segment Color Schemes

### Default Color Palette (Slicer)

Slicer uses automatic color assignment:

```python
DEFAULT_COLORS = [
    (0.81, 0.27, 0.39),  # Red
    (0.30, 0.77, 0.31),  # Green
    (0.15, 0.47, 0.81),  # Blue
    (0.99, 0.77, 0.05),  # Yellow
    (0.99, 0.35, 0.86),  # Magenta
    (0.12, 0.85, 0.93),  # Cyan
    (1.00, 0.65, 0.00),  # Orange
    (0.63, 0.32, 0.18),  # Brown
]

def assign_segment_color(segment_index):
    """Automatically assign color based on index"""
    return DEFAULT_COLORS[segment_index % len(DEFAULT_COLORS)]
```

### Custom Color Schemes

Medical imaging conventions:

```
Tumor/Lesion:    Red (#FF4444)
Organ:           Green (#44FF44) or Gold (#FFD700)
Vessel:          Red (#FF0000) for artery, Blue (#0000FF) for vein
Bone:            White (#FFFFFF) or Light Gray (#C0C0C0)
Muscle:          Red (#8B4513)
Fat:             Yellow (#FFE4B5)
Air/Cavity:      Dark Gray (#404040)
```

---

## Visibility Toggle Strategies

### Per-Segment Toggle

```python
def toggle_segment_visibility(seg_node, segment_id):
    """Toggle visibility of single segment"""
    display_node = seg_node.GetDisplayNode()
    current = display_node.GetVisibility(segment_id)
    display_node.SetVisibility(segment_id, not current)
```

### Opacity Slider

```python
def set_segment_opacity(seg_node, segment_id, opacity):
    """Set opacity (0-1) for segment"""
    display_node = seg_node.GetDisplayNode()
    display_node.SetSegmentOpacity(segment_id, opacity)
    
    # Triggers re-render
```

### 2D vs 3D Toggle

```python
def toggle_2d_display(seg_node, segment_id):
    """Show/hide on slice views"""
    display_node = seg_node.GetDisplayNode()
    current = display_node.GetShow2D(segment_id)
    display_node.SetShow2D(segment_id, not current)

def toggle_3d_display(seg_node, segment_id):
    """Show/hide in 3D view"""
    display_node = seg_node.GetDisplayNode()
    current = display_node.GetShow3D(segment_id)
    display_node.SetShow3D(segment_id, not current)
```

---

## Magic Viewer Integration Strategy

### Current Status
```
Segmentation support skeleton exists
Need to implement:
- Load segmentation files (NIfTI, NRRD, STL)
- Create display nodes
- Toggle visibility per segment
- Render on slices and 3D view
- Save segmentation with session
```

### Implementation Steps

**Step 1: Create Segmentation Node Class**
```python
# In segmentation.py (new module)
class SegmentationNode:
    def __init__(self, filename):
        self.filename = filename
        self.segments = {}  # {segment_id: Segment}
        self.load_from_file(filename)
    
    def add_segment(self, segment_id, name, color):
        segment = Segment(segment_id, name, color)
        self.segments[segment_id] = segment
    
    def load_from_file(self, filename):
        # Load NIfTI/NRRD/STL based on extension
        pass
```

**Step 2: Create Display Manager**
```python
# In segmentation.py
class SegmentationDisplayManager:
    def __init__(self, segmentation_node):
        self.seg_node = segmentation_node
        self.display_props = {}  # Per-segment display properties
    
    def toggle_segment_visibility(self, segment_id):
        pass
    
    def set_segment_opacity(self, segment_id, opacity):
        pass
    
    def set_segment_color(self, segment_id, color):
        pass
```

**Step 3: Add to UI**
```python
# In ui_layout.py
class SegmentationPanel(QWidget):
    def __init__(self):
        self.segment_list = QListWidget()  # List of segments
        self.opacity_slider = QSlider()    # Global opacity
        self.color_button = QPushButton()  # Color picker
        self.visibility_checkbox = QCheckBox()
```

**Step 4: Connect to Viewer**
```python
# In viewer_core.py
def load_segmentation(self, filename):
    seg_node = SegmentationNode(filename)
    self.display_manager = SegmentationDisplayManager(seg_node)
    self._render_segmentation_2d()
    self._render_segmentation_3d()
```

---

## Common Segmentation File Formats

### NIfTI (.nii, .nii.gz)
- Standard medical imaging format
- Integer values = segment IDs
- Can store multiple segments in one file
- Slicer native format for segmentations

### NRRD (.seg.nrrd)
- Slicer's native segmentation format
- Contains metadata about segments
- Includes color/label information
- Compressed support

### STL (.stl)
- Triangle mesh surface format
- One file per segment
- Best for 3D visualization
- No 2D slice support directly

### Labelmap (Binary image)
- Simple integer array
- Each value = segment ID
- 0 = background
- Used internally by Slicer

---

## Learning Checklist

Before implementing segmentation display:

- [ ] Understand segment concept (labeled regions)
- [ ] Know difference between labelmap and surface representations
- [ ] Understand 2D vs 3D display modes
- [ ] Know how to load segmentation files
- [ ] Understand color/opacity per segment
- [ ] Know how to toggle visibility
- [ ] Understand display node concept
- [ ] Know how to render contours on 2D slices
- [ ] Know how to render surfaces in 3D
- [ ] Understand marching cubes algorithm (surface generation)

---

## Tips for Implementation

✓ Start with 2D slice visualization
✓ Use contour finding for 2D display
✓ Use marching cubes for 3D surfaces
✓ Support multi-segment files
✓ Use automatic color palette for new segments
✓ Allow per-segment opacity control
✓ Allow per-segment visibility toggle
✓ Show segment list in UI
✓ Save segment colors/visibility to session

---

## Performance Considerations

### 2D Slice Display
- Fast (contour extraction)
- Low memory
- Good for interactive browsing

### 3D Surface Display
- Slower (marching cubes)
- High memory for large segmentations
- Good for final visualization
- Cache meshes after first generation

### Optimization Tips
- Decimate high-polygon meshes
- Use LOD (level of detail) for distant objects
- Cache computed surfaces
- Use GPU rendering for large datasets

---

## References

- [3D Slicer Segmentation Documentation](https://slicer.readthedocs.io)
- [VTK Marching Cubes](https://examples.vtk.org)
- [NIfTI Format](https://nifti.nimh.nih.gov/)
- [NRRD Format](http://teem.sourceforge.net/nrrd/)

---

**End of Reference Guide**

Last Updated: 2025
Source: 3D Slicer Documentation
