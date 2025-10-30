# Slicer MRML Slice Node - Reference Guide

## Overview

This document explains how 3D Slicer uses MRML (Medical Reality Markup Language) Slice Nodes to save and manage slice plane positions, orientations, and properties. Study this to understand best practices for implementing persistent slice bookmarks in Magic Viewer.

**SOURCE:** 3D Slicer MRML Architecture
**LICENSE:** Creative Commons (Free to reference and learn)
**PURPOSE:** Learn how Slicer saves slice state before implementing persistent slice nodes in Magic Viewer

---

## What Is an MRML Slice Node?

An MRML Slice Node stores the complete state of a slice view:

```
SliceNode
├── Position (origin of slice plane in 3D space)
├── Orientation (normal vector of slice plane)
├── Dimensions (size of slice in pixels)
├── Spacing (physical units per pixel)
├── Field of View (zoom level)
├── Label (e.g., "Red", "Yellow", "Green")
└── Visibility and rendering properties
```

---

## Slicer's MRML Structure

### File Structure

```
Slicer/
├── Libs/
│   └── MRML/
│       ├── Core/
│       │   ├── vtkMRMLSliceNode.h/.cxx
│       │   ├── vtkMRMLVolumeNode.h/.cxx
│       │   ├── vtkMRMLSceneNode.h/.cxx
│       │   └── vtkMRMLNode.h/.cxx (base class)
│       ├── DisplayableManager/
│       │   └── vtkMRMLSliceViewDisplayableManager.cxx
│       └── Logic/
│           ├── vtkMRMLSliceLogic.cxx
│           └── vtkMRMLApplicationLogic.cxx
```

### MRML Scene File Format

Slicer saves scenes as XML:

```xml
<?xml version="1.0"?>
<MRML version="Slicer4.4.0">
  
  <!-- Volume Node -->
  <VolumeArchetypeStorage hideFromEditors="true">
    ...
  </VolumeArchetypeStorage>
  <Volume id="vtkMRMLVolumeNode1" name="CT">
    <StorageNodeRef id="vtkMRMLVolumeArchetypeStorageNode1"/>
  </Volume>
  
  <!-- Slice Nodes -->
  <SliceComposite id="vtkMRMLSliceCompositeNode1" name="Red">
    <BackgroundVolume id="vtkMRMLVolumeNode1"/>
    <LabelMapVolume id=""/>
    <Foreground id=""/>
  </SliceComposite>
  
  <SliceNode id="vtkMRMLSliceNode1" name="Red" 
    SliceToRAS="
      1 0 0 0
      0 1 0 0
      0 0 1 0
      0 0 0 1"
    FieldOfView="256 256 1"
    dimensions="512 512 1"
    spacing="0.5 0.5 1"
    visibility="1"
    label="Red"/>
  
  <SliceNode id="vtkMRMLSliceNode2" name="Yellow"
    SliceToRAS="
      1 0 0 0
      0 0 1 0
      0 -1 0 0
      0 0 0 1"
    FieldOfView="256 256 1"
    dimensions="512 512 1"
    spacing="0.5 0.5 1"
    visibility="1"
    label="Yellow"/>
  
  <SliceNode id="vtkMRMLSliceNode3" name="Green"
    SliceToRAS="
      0 0 -1 0
      1 0 0 0
      0 -1 0 0
      0 0 0 1"
    FieldOfView="256 256 1"
    dimensions="512 512 1"
    spacing="0.5 0.5 1"
    visibility="1"
    label="Green"/>
  
</MRML>
```

---

## Core Concepts

### SliceToRAS Matrix

The most important part of a slice node is the `SliceToRAS` matrix:

```
SliceToRAS = 4x4 transformation matrix
├── Row 0: X-axis in RAS (Right-Anterior-Superior)
├── Row 1: Y-axis in RAS
├── Row 2: Z-axis in RAS (normal to slice)
└── Row 3: Translation (origin position)

Example - Axial slice (looking down Z):
[ 1  0  0  0 ]  <- X-axis points Right
[ 0  1  0  0 ]  <- Y-axis points Anterior
[ 0  0  1  0 ]  <- Z-axis points Superior (normal)
[ 0  0  0  1 ]  <- Origin at (0,0,0)

Example - Sagittal slice (YZ plane):
[ 0  0 -1  0 ]  <- X-axis points Posterior
[ 1  0  0  0 ]  <- Y-axis points Superior
[ 0  1  0  0 ]  <- Z-axis points Right (normal)
[ 0  0  0  1 ]  <- Origin

Example - Coronal slice (XZ plane):
[ 1  0  0  0 ]  <- X-axis points Right
[ 0  0 -1  0 ]  <- Y-axis points Anterior
[ 0  1  0  0 ]  <- Z-axis points Superior (normal)
[ 0  0  0  1 ]  <- Origin
```

### RAS Coordinate System

Slicer uses RAS (Right-Anterior-Superior):

```
   Right (R)  ← Positive X
   ↓
   +---+---+---+
   |   |   |   |
   +---+---+---+ Anterior (A) - Positive Y
   |   |   |   |
   +---+---+---+
   
   Superior (S) - Positive Z (pointing out of page)
```

### Field of View

Controls zoom level:

```
FieldOfView = [width, height, depth]
Example: "256 256 1"
├── Width:  256 mm (X direction)
├── Height: 256 mm (Y direction)
└── Depth:  1 mm   (Z direction, usually 1 for 2D)

Smaller FOV = More zoomed in
Larger FOV = More zoomed out
```

---

## Python Representation

### Equivalent SliceNode in Python

```python
class SliceNode:
    """Represents a Slicer slice plane"""
    
    def __init__(self):
        # Identity (4x4 matrix)
        self.slice_to_ras = np.eye(4)
        
        # Dimensions in pixels
        self.dimensions = [512, 512, 1]
        
        # Physical spacing
        self.spacing = [0.5, 0.5, 1.0]  # mm per pixel
        
        # Zoom level
        self.field_of_view = [256, 256, 1]  # mm
        
        # Identification
        self.name = "Red"
        self.label = "Red"
        
        # Visibility
        self.visibility = True
        self.opacity = 1.0
    
    def get_position(self):
        """Extract origin (position) from matrix"""
        return self.slice_to_ras[0:3, 3]  # Last column, first 3 rows
    
    def set_position(self, x, y, z):
        """Set slice position"""
        self.slice_to_ras[0:3, 3] = [x, y, z]
    
    def get_normal(self):
        """Extract normal vector (Z-axis from matrix)"""
        return self.slice_to_ras[2, 0:3]  # Row 2, first 3 columns
    
    def set_normal(self, nx, ny, nz):
        """Set slice orientation"""
        normal = np.array([nx, ny, nz])
        normal = normal / np.linalg.norm(normal)  # Normalize
        self.slice_to_ras[2, 0:3] = normal
    
    def to_dict(self):
        """Serialize to dictionary (for JSON)"""
        return {
            'name': self.name,
            'label': self.label,
            'position': self.get_position().tolist(),
            'normal': self.get_normal().tolist(),
            'field_of_view': self.field_of_view,
            'dimensions': self.dimensions,
            'spacing': self.spacing,
            'visibility': self.visibility
        }
    
    @classmethod
    def from_dict(cls, data):
        """Deserialize from dictionary"""
        node = cls()
        node.name = data.get('name', 'Slice')
        node.label = data.get('label', 'Slice')
        node.set_position(*data['position'])
        node.set_normal(*data['normal'])
        node.field_of_view = data['field_of_view']
        node.dimensions = data['dimensions']
        node.spacing = data['spacing']
        node.visibility = data['visibility']
        return node
```

---

## Slicer's Three Standard Slices

### Red Slice (Axial)
- Views along Z-axis
- Shows XY plane
- Looking down from top
- Normal: (0, 0, 1)

```
SliceToRAS:
[ 1  0  0  0 ]
[ 0  1  0  0 ]
[ 0  0  1  0 ]
[ 0  0  0  1 ]
```

### Yellow Slice (Sagittal)
- Views along X-axis  
- Shows YZ plane
- Looking from left side
- Normal: (1, 0, 0)

```
SliceToRAS:
[ 0  0 -1  0 ]
[ 1  0  0  0 ]
[ 0  1  0  0 ]
[ 0  0  0  1 ]
```

### Green Slice (Coronal)
- Views along Y-axis
- Shows XZ plane
- Looking from front
- Normal: (0, 1, 0)

```
SliceToRAS:
[ 1  0  0  0 ]
[ 0  0 -1  0 ]
[ 0  1  0  0 ]
[ 0  0  0  1 ]
```

---

## How Slicer Saves Slices

### Step 1: Collect SliceNode Data

```python
def save_slice(slice_node, output_dict):
    """Save slice node state"""
    output_dict['SliceNode'] = {
        'id': slice_node.id,
        'name': slice_node.name,
        'SliceToRAS': slice_node.slice_to_ras.tolist(),
        'FieldOfView': slice_node.field_of_view,
        'dimensions': slice_node.dimensions,
        'spacing': slice_node.spacing,
        'visibility': slice_node.visibility,
        'label': slice_node.label
    }
```

### Step 2: Write to XML/JSON

```python
def save_scene(scene_dict, filename):
    """Save entire scene"""
    if filename.endswith('.mrml'):
        # Write MRML XML format (Slicer native)
        write_mrml_xml(scene_dict, filename)
    elif filename.endswith('.json'):
        # Write JSON format (easier to parse)
        import json
        with open(filename, 'w') as f:
            json.dump(scene_dict, f, indent=2)
```

### Step 3: Restore from File

```python
def load_scene(filename):
    """Load scene from file"""
    if filename.endswith('.mrml'):
        scene_dict = read_mrml_xml(filename)
    elif filename.endswith('.json'):
        import json
        with open(filename, 'r') as f:
            scene_dict = json.load(f)
    
    # Recreate slice nodes
    slice_nodes = {}
    for slice_key, slice_data in scene_dict.get('slices', {}).items():
        node = SliceNode.from_dict(slice_data)
        slice_nodes[slice_key] = node
    
    return slice_nodes
```

---

## Magic Viewer Integration Strategy

### Current Status
```
slice_nodes.py exists as skeleton
slice_nodes manager needs enhancement
Session save/load needs improvement
Need persistent slice bookmarks
```

### Implementation Steps

**Step 1: Enhanced SliceNode Class**
```python
# In slice_nodes.py
import numpy as np
from datetime import datetime

class SliceNode:
    """Bookmark for slice position and orientation"""
    
    def __init__(self, name, position, normal):
        self.id = f"SliceNode_{int(datetime.now().timestamp())}"
        self.name = name
        self.label = name.replace(' ', '_')
        
        # Build SliceToRAS matrix
        self.slice_to_ras = np.eye(4)
        self.set_position(position)
        self.set_normal(normal)
        
        # Slicer-compatible properties
        self.field_of_view = [256, 256, 1]
        self.dimensions = [512, 512, 1]
        self.spacing = [0.5, 0.5, 1.0]
        self.visibility = True
        self.opacity = 1.0
        
        # Metadata
        self.created_at = datetime.now().isoformat()
        self.description = ""
    
    def set_position(self, position):
        """Set slice plane position"""
        self.slice_to_ras[0:3, 3] = position
    
    def set_normal(self, normal):
        """Set slice plane orientation"""
        normal = np.array(normal)
        normal = normal / np.linalg.norm(normal)
        self.slice_to_ras[2, 0:3] = normal
    
    def get_position(self):
        return self.slice_to_ras[0:3, 3].tolist()
    
    def get_normal(self):
        return self.slice_to_ras[2, 0:3].tolist()
    
    def to_dict(self):
        """Serialize to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'label': self.label,
            'position': self.get_position(),
            'normal': self.get_normal(),
            'field_of_view': self.field_of_view,
            'dimensions': self.dimensions,
            'spacing': self.spacing,
            'visibility': self.visibility,
            'opacity': self.opacity,
            'created_at': self.created_at,
            'description': self.description
        }
    
    @classmethod
    def from_dict(cls, data):
        """Deserialize from dictionary"""
        node = cls(
            data['name'],
            data['position'],
            data['normal']
        )
        node.id = data.get('id', node.id)
        node.field_of_view = data.get('field_of_view', node.field_of_view)
        node.dimensions = data.get('dimensions', node.dimensions)
        node.spacing = data.get('spacing', node.spacing)
        node.visibility = data.get('visibility', node.visibility)
        node.opacity = data.get('opacity', node.opacity)
        node.created_at = data.get('created_at', node.created_at)
        node.description = data.get('description', node.description)
        return node
```

**Step 2: Enhanced SliceNodeManager**
```python
class SliceNodeManager:
    """Manage multiple slice bookmarks"""
    
    def __init__(self):
        self.nodes = {}  # {node_id: SliceNode}
        self.default_nodes = self._create_default_slices()
    
    def _create_default_slices(self):
        """Create Red/Yellow/Green like Slicer"""
        defaults = {
            'red': SliceNode('Red Axial', [0, 0, 0], [0, 0, 1]),
            'yellow': SliceNode('Yellow Sagittal', [0, 0, 0], [1, 0, 0]),
            'green': SliceNode('Green Coronal', [0, 0, 0], [0, 1, 0])
        }
        return defaults
    
    def create_bookmark(self, name, position, normal):
        """Create new slice bookmark"""
        node = SliceNode(name, position, normal)
        self.nodes[node.id] = node
        return node.id
    
    def restore_bookmark(self, node_id):
        """Get slice state from bookmark"""
        if node_id in self.nodes:
            return self.nodes[node_id]
        return None
    
    def list_bookmarks(self):
        """Get all bookmarks"""
        return list(self.nodes.values())
    
    def save_to_json(self, filename):
        """Save all bookmarks to JSON"""
        import json
        data = {
            'slices': {
                node_id: node.to_dict()
                for node_id, node in self.nodes.items()
            }
        }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_from_json(self, filename):
        """Load bookmarks from JSON"""
        import json
        with open(filename, 'r') as f:
            data = json.load(f)
        
        self.nodes = {}
        for node_id, node_data in data.get('slices', {}).items():
            node = SliceNode.from_dict(node_data)
            self.nodes[node.id] = node
```

**Step 3: Session Integration**
```python
# In session_state.py
def save_session(filename):
    """Save entire session including slices"""
    session_data = {
        'version': '1.0',
        'volume': save_volume_state(),
        'presets': save_preset_state(),
        'slices': slice_node_manager.to_dict(),  # NEW
        'segmentations': save_segmentation_state(),
        'timestamp': datetime.now().isoformat()
    }
    
    import json
    with open(filename, 'w') as f:
        json.dump(session_data, f, indent=2)

def load_session(filename):
    """Load entire session"""
    import json
    with open(filename, 'r') as f:
        session_data = json.load(f)
    
    # Restore slices
    for slice_data in session_data.get('slices', []):
        node = SliceNode.from_dict(slice_data)
        slice_node_manager.nodes[node.id] = node
```

**Step 4: UI Integration**
```python
# In ui_layout.py
class SlicePanel(QWidget):
    def __init__(self):
        self.bookmark_list = QListWidget()
        self.create_button = QPushButton("Create Slice")
        self.delete_button = QPushButton("Delete")
        self.rename_button = QPushButton("Rename")
        
        self.bookmark_list.itemDoubleClicked.connect(self.restore_slice)
        self.create_button.clicked.connect(self.create_slice_bookmark)
        self.delete_button.clicked.connect(self.delete_slice_bookmark)
    
    def create_slice_bookmark(self):
        """Save current slice as bookmark"""
        name = QInputDialog.getText(self, "Save Slice", "Slice name:")[0]
        if name:
            current_position = viewer.get_current_slice_position()
            current_normal = viewer.get_current_slice_normal()
            slice_node_manager.create_bookmark(name, current_position, current_normal)
            self.update_bookmark_list()
    
    def restore_slice(self, item):
        """Restore slice from bookmark"""
        slice_name = item.text()
        node = slice_node_manager.find_by_name(slice_name)
        viewer.set_slice_plane(node.get_position(), node.get_normal())
    
    def update_bookmark_list(self):
        """Update list display"""
        self.bookmark_list.clear()
        for node in slice_node_manager.list_bookmarks():
            self.bookmark_list.addItem(node.name)
```

---

## JSON Format for Slice Bookmarks

```json
{
  "slices": {
    "SliceNode_1234567890": {
      "id": "SliceNode_1234567890",
      "name": "Tumor Center",
      "label": "Tumor_Center",
      "position": [125.3, 98.5, 45.2],
      "normal": [0.0, 0.0, 1.0],
      "field_of_view": [256, 256, 1],
      "dimensions": [512, 512, 1],
      "spacing": [0.5, 0.5, 1.0],
      "visibility": true,
      "opacity": 1.0,
      "created_at": "2025-10-29T14:30:45.123456",
      "description": "Axial view through tumor center"
    },
    "SliceNode_1234567891": {
      "id": "SliceNode_1234567891",
      "name": "Vessel Crossing",
      "label": "Vessel_Crossing",
      "position": [156.2, 120.1, 78.9],
      "normal": [1.0, 0.0, 0.0],
      "field_of_view": [256, 256, 1],
      "dimensions": [512, 512, 1],
      "spacing": [0.5, 0.5, 1.0],
      "visibility": true,
      "opacity": 1.0,
      "created_at": "2025-10-29T14:35:22.456789",
      "description": "Sagittal view showing vessel crossing"
    }
  }
}
```

---

## Learning Checklist

Before implementing persistent slices:

- [ ] Understand SliceToRAS matrix concept
- [ ] Know RAS coordinate system
- [ ] Understand FieldOfView (zoom) concept
- [ ] Know how to extract position from matrix
- [ ] Know how to extract normal from matrix
- [ ] Understand Slicer's Red/Yellow/Green convention
- [ ] Know how to serialize slice to JSON
- [ ] Know how to deserialize slice from JSON
- [ ] Understand matrix transformations
- [ ] Know how to restore slice state

---

## Performance Tips

✓ Cache slice computations
✓ Use numpy arrays for matrix operations
✓ Store bookmarks in JSON (human readable)
✓ Lazy-load slice data
✓ Batch update multiple slices

---

## References

- [3D Slicer MRML Documentation](https://slicer.readthedocs.io)
- [VTK Transformations](https://examples.vtk.org)
- [NumPy Matrix Operations](https://numpy.org)
- [RAS Coordinate System](https://en.wikipedia.org/wiki/Anatomical_position)

---

**End of Reference Guide**

Last Updated: 2025
Source: 3D Slicer MRML Architecture
