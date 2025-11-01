# Magic Viewer - Code Reference Guide

## 📖 Overview

This guide shows you how to reference, import, and use code across the Magic Viewer project.

---

## 🔍 Part 1: Module Structure & Imports

### Project Package Structure

```
magic_viewer/                    ← Main package
├── __init__.py                 ← Package initialization
├── main.py                     ← Entry point
├── viewer_core.py              ← Core viewer
├── view_presets.py             ← Presets
├── clipping.py                 ← Clipping tools
├── slice_nodes.py              ← Slice bookmarks
├── camera_manager.py           ← Camera control
├── filters.py                  ← Image filters
├── loader.py                   ← File loading
├── file_io.py                  ← Export functions
├── session_state.py            ← Session management
├── library_browser.py          ← File browser
├── snapshot.py                 ← Screenshots
├── ui_layout.py                ← Main UI
├── spec_kit_integration.py     ← Design system
└── spec_kit_examples.py        ← Examples
```

### How Imports Work

**From project root directory:**
```python
# Import a module
from magic_viewer import main
from magic_viewer import viewer_core

# Import a class from a module
from magic_viewer.viewer_core import ViewerCore
from magic_viewer.view_presets import ViewPresets
from magic_viewer.clipping import ClippingTool
```

**From within the package:**
```python
# If you're inside magic_viewer/ui_layout.py
from .spec_kit_integration import SpecKitButton, SpecKitTheme
from .viewer_core import ViewerCore
from .session_state import SessionState
```

---

## 🎯 Part 2: Core Modules Reference

### 1. ViewerCore - Volume Rendering

**Location:** `magic_viewer/viewer_core.py`

**Import:**
```python
from magic_viewer.viewer_core import ViewerCore
```

**Class Definition:**
```python
class ViewerCore:
    """Main viewer core for VTK-based volume rendering"""
    
    def __init__(self):
        self.plotter = pv.Plotter()
        self.volume_data = None
        self.segmentation_data = None
        self.actors = []
    
    def load_volume(self, filepath):
        """Load volume from file"""
        pass
    
    def load_segmentation(self, filepath):
        """Load segmentation from file"""
        pass
    
    def render(self):
        """Render current scene"""
        self.plotter.show()
    
    def clear(self):
        """Clear all actors"""
        self.plotter.clear()
```

**Usage Example:**
```python
from magic_viewer.viewer_core import ViewerCore

# Create viewer instance
viewer = ViewerCore()

# Load volume
viewer.load_volume("path/to/volume.nrrd")

# Load segmentation
viewer.load_segmentation("path/to/segmentation.stl")

# Render
viewer.render()

# Clear scene
viewer.clear()
```

---

### 2. ViewPresets - Visualization Presets

**Location:** `magic_viewer/view_presets.py`

**Import:**
```python
from magic_viewer.view_presets import ViewPresets
```

**Class Definition:**
```python
class ViewPresets:
    """Predefined visualization presets"""
    
    BONE = {
        "name": "Bone",
        "window_level": 400,
        "window_width": 1500,
        "opacity": 1.0,
    }
    
    SOFT_TISSUE = {
        "name": "Soft Tissue",
        "window_level": 50,
        "window_width": 400,
        "opacity": 1.0,
    }
    
    AIRWAY = {
        "name": "Airway (MinIP)",
        "window_level": -500,
        "window_width": 1500,
        "opacity": 1.0,
        "render_type": "minip",
    }
    
    XRAY = {
        "name": "X-ray (MIP)",
        "window_level": 100,
        "window_width": 1000,
        "opacity": 1.0,
        "render_type": "mip",
    }
    
    EDGE_POP = {
        "name": "Edge Pop",
        "window_level": 100,
        "window_width": 800,
        "opacity": 0.8,
        "edge_enhancement": True,
    }
    
    @staticmethod
    def get_all():
        """Return all available presets"""
        return [
            ViewPresets.BONE,
            ViewPresets.SOFT_TISSUE,
            ViewPresets.AIRWAY,
            ViewPresets.XRAY,
            ViewPresets.EDGE_POP,
        ]
```

**Usage Example:**
```python
from magic_viewer.view_presets import ViewPresets

# Access individual preset
bone_preset = ViewPresets.BONE
print(bone_preset["window_level"])  # 400
print(bone_preset["name"])          # "Bone"

# Get all presets
all_presets = ViewPresets.get_all()
for preset in all_presets:
    print(f"- {preset['name']}")

# Use preset configuration
window_level = ViewPresets.SOFT_TISSUE["window_level"]
window_width = ViewPresets.SOFT_TISSUE["window_width"]
```

---

### 3. ClippingTool - Interactive Clipping

**Location:** `magic_viewer/clipping.py`

**Import:**
```python
from magic_viewer.clipping import ClippingTool
```

**Class Definition:**
```python
class ClippingTool:
    """Interactive clipping plane and box tools"""
    
    def __init__(self, viewer):
        self.viewer = viewer
        self.clip_planes = []
        self.clip_boxes = []
    
    def add_clip_plane(self, position, normal):
        """Add an interactive clip plane"""
        pass
    
    def add_clip_box(self, bounds):
        """Add an interactive clip box"""
        pass
    
    def remove_clip_plane(self, index):
        """Remove clip plane by index"""
        pass
    
    def toggle_clip_visibility(self, index):
        """Toggle clip plane visibility"""
        pass
```

**Usage Example:**
```python
from magic_viewer.clipping import ClippingTool
from magic_viewer.viewer_core import ViewerCore

# Create viewer and clipping tool
viewer = ViewerCore()
clipping = ClippingTool(viewer)

# Add clipping plane
clipping.add_clip_plane(
    position=(0, 0, 0),
    normal=(1, 0, 0)
)

# Add clipping box
clipping.add_clip_box(bounds=(-10, 10, -10, 10, -10, 10))

# Remove clip plane
clipping.remove_clip_plane(0)

# Toggle visibility
clipping.toggle_clip_visibility(0)
```

---

### 4. SliceNode & SliceNodeManager - Slice Bookmarks

**Location:** `magic_viewer/slice_nodes.py`

**Import:**
```python
from magic_viewer.slice_nodes import SliceNode, SliceNodeManager
```

**Class Definition:**
```python
class SliceNode:
    """Represents a saved slice view as 2D plane in 3D space"""
    
    def __init__(self, label="", orientation="axial", position=(0, 0, 0)):
        self.label = label
        self.orientation = orientation  # axial, coronal, sagittal, oblique
        self.position = position
        self.visible = True
        self.thumbnail = None
    
    def to_dict(self):
        """Export as dictionary"""
        return {
            "label": self.label,
            "orientation": self.orientation,
            "position": self.position,
            "visible": self.visible,
        }
    
    @staticmethod
    def from_dict(data):
        """Create from dictionary"""
        node = SliceNode(
            label=data.get("label", ""),
            orientation=data.get("orientation", "axial"),
            position=tuple(data.get("position", (0, 0, 0))),
        )
        node.visible = data.get("visible", True)
        return node

class SliceNodeManager:
    """Manage collection of slice nodes"""
    
    def __init__(self):
        self.nodes = []
    
    def add_node(self, node):
        """Add slice node"""
        self.nodes.append(node)
    
    def remove_node(self, index):
        """Remove slice node"""
        if 0 <= index < len(self.nodes):
            self.nodes.pop(index)
    
    def toggle_visibility(self, index):
        """Toggle visibility"""
        if 0 <= index < len(self.nodes):
            self.nodes[index].visible = not self.nodes[index].visible
    
    def get_all_nodes(self):
        """Get all nodes"""
        return self.nodes
```

**Usage Example:**
```python
from magic_viewer.slice_nodes import SliceNode, SliceNodeManager

# Create manager
manager = SliceNodeManager()

# Create slice nodes
axial_node = SliceNode(
    label="Axial Slice 1",
    orientation="axial",
    position=(0, 0, 0)
)

coronal_node = SliceNode(
    label="Coronal Slice 1",
    orientation="coronal",
    position=(0, 50, 0)
)

# Add nodes
manager.add_node(axial_node)
manager.add_node(coronal_node)

# Toggle visibility
manager.toggle_visibility(0)

# Get all nodes
nodes = manager.get_all_nodes()
for node in nodes:
    print(f"{node.label}: {node.orientation}")

# Convert to dictionary (for saving)
node_dict = axial_node.to_dict()

# Restore from dictionary
restored = SliceNode.from_dict(node_dict)
```

---

### 5. FileLoader - Multi-Format File Loading

**Location:** `magic_viewer/loader.py`

**Import:**
```python
from magic_viewer.loader import FileLoader
```

**Supported Formats:**
```python
FileLoader.SUPPORTED_VOLUMES      # ['.dcm', '.nrrd', '.nii', '.nii.gz']
FileLoader.SUPPORTED_SEGMENTATIONS # ['.stl', '.vtk', '.seg.nrrd']
```

**Class Definition:**
```python
class FileLoader:
    """Load various surgical imaging file formats"""
    
    @staticmethod
    def load_dicom(filepath):
        """Load DICOM file"""
        pass
    
    @staticmethod
    def load_nrrd(filepath):
        """Load NRRD file"""
        pass
    
    @staticmethod
    def load_nifti(filepath):
        """Load NIfTI file"""
        pass
    
    @staticmethod
    def load_stl(filepath):
        """Load STL file"""
        pass
    
    @staticmethod
    def load_volume(filepath):
        """Automatically detect and load volume"""
        pass
    
    @staticmethod
    def load_segmentation(filepath):
        """Automatically detect and load segmentation"""
        pass
```

**Usage Example:**
```python
from magic_viewer.loader import FileLoader

# Auto-detect and load volume
volume = FileLoader.load_volume("patient.nrrd")

# Load specific format
dicom_data = FileLoader.load_dicom("scan.dcm")
nifti_data = FileLoader.load_nifti("brain.nii.gz")

# Auto-detect and load segmentation
segmentation = FileLoader.load_segmentation("tumor.stl")

# Load specific format
mesh = FileLoader.load_stl("segmentation.stl")

# Check supported formats
print(FileLoader.SUPPORTED_VOLUMES)
print(FileLoader.SUPPORTED_SEGMENTATIONS)
```

---

### 6. SessionState - Project State Management

**Location:** `magic_viewer/session_state.py`

**Import:**
```python
from magic_viewer.session_state import SessionState
```

**Class Definition:**
```python
class SessionState:
    """Manage complete session state"""
    
    def __init__(self):
        self.session_name = "Untitled"
        self.created_at = datetime.now().isoformat()
        self.last_modified = datetime.now().isoformat()
        self.volume_path = None
        self.segmentations = []
        self.slice_nodes = []
        self.camera_views = {}
        self.active_preset = "Bone"
        self.clipping_planes = []
    
    def add_segmentation(self, seg_path):
        """Add segmentation file path"""
        if seg_path not in self.segmentations:
            self.segmentations.append(seg_path)
    
    def add_slice_node(self, node):
        """Add slice node"""
        self.slice_nodes.append(node.to_dict())
    
    def save_session(self, filepath):
        """Save session to .magic_session.json"""
        pass
    
    @staticmethod
    def load_session(filepath):
        """Load session from .magic_session.json"""
        pass
```

**Usage Example:**
```python
from magic_viewer.session_state import SessionState
from magic_viewer.slice_nodes import SliceNode

# Create session
session = SessionState()
session.session_name = "Patient ABC - 2025-10-29"
session.volume_path = "patient_volume.nrrd"

# Add segmentations
session.add_segmentation("tumor.stl")
session.add_segmentation("organ.stl")

# Add slice nodes
slice_node = SliceNode("Axial View", "axial", (0, 0, 0))
session.add_slice_node(slice_node)

# Set active preset
session.active_preset = "Soft Tissue"

# Save session
session.save_session("session.magic_session.json")

# Load session
loaded_session = SessionState.load_session("session.magic_session.json")
print(f"Session: {loaded_session.session_name}")
print(f"Volume: {loaded_session.volume_path}")
```

---

## 🎨 Part 3: Design System & UI References

### 1. SpecKitTheme - Centralized Theme

**Location:** `magic_viewer/spec_kit_integration.py`

**Import:**
```python
from magic_viewer.spec_kit_integration import SpecKitTheme
```

**Class Definition:**
```python
class SpecKitTheme:
    """Spec Kit-inspired theme for Magic Viewer"""
    
    COLORS = {
        "primary": "#0e639c",
        "primary_hover": "#1177bb",
        "primary_active": "#0a4a7f",
        "background": "#1e1e1e",
        "surface": "#2d2d2d",
        "border": "#3c3c3c",
        "text": "#e0e0e0",
        "text_secondary": "#999999",
        "success": "#4ec9b0",
        "warning": "#ce9178",
        "error": "#f48771",
        "accent": "#569cd6",
    }
    
    FONTS = {
        "display": ("Arial", 24, QFont.Bold),
        "heading": ("Arial", 18, QFont.Bold),
        "subheading": ("Arial", 14, QFont.Bold),
        "body": ("Arial", 11, QFont.Normal),
        "small": ("Arial", 9, QFont.Normal),
    }
    
    @staticmethod
    def get_stylesheet():
        """Get complete stylesheet"""
        pass
    
    @staticmethod
    def get_color(key):
        """Get color from theme"""
        pass
    
    @staticmethod
    def get_font(style="body"):
        """Get font from theme"""
        pass
```

**Usage Example:**
```python
from magic_viewer.spec_kit_integration import SpecKitTheme

# Get color
primary_color = SpecKitTheme.get_color("primary")      # "#0e639c"
success_color = SpecKitTheme.get_color("success")      # "#4ec9b0"

# Get font
heading_font = SpecKitTheme.get_font("heading")
body_font = SpecKitTheme.get_font("body")

# Get complete stylesheet
stylesheet = SpecKitTheme.get_stylesheet()
app.setStyleSheet(stylesheet)

# Access colors directly
colors = SpecKitTheme.COLORS
print(colors["primary"])      # "#0e639c"
print(colors["background"])   # "#1e1e1e"
```

---

### 2. SpecKitButton - Styled Button

**Location:** `magic_viewer/spec_kit_integration.py`

**Import:**
```python
from magic_viewer.spec_kit_integration import SpecKitButton
```

**Class Definition:**
```python
class SpecKitButton(QPushButton):
    """Spec Kit-styled button component"""
    
    def __init__(self, text, variant="primary"):
        super().__init__(text)
        self.variant = variant
        self.setMinimumHeight(36)
        self.setCursor(Qt.PointingHandCursor)
        self.setFont(SpecKitTheme.get_font("small"))
```

**Usage Example:**
```python
from PySide6.QtWidgets import QVBoxLayout, QWidget
from magic_viewer.spec_kit_integration import SpecKitButton

# Create layout
layout = QVBoxLayout()

# Create buttons
load_btn = SpecKitButton("📁 Load Volume", "primary")
save_btn = SpecKitButton("💾 Save Session", "primary")

# Add to layout
layout.addWidget(load_btn)
layout.addWidget(save_btn)

# Connect signals
load_btn.clicked.connect(load_file)
save_btn.clicked.connect(save_file)
```

---

### 3. SpecKitLabel - Typography Label

**Location:** `magic_viewer/spec_kit_integration.py`

**Import:**
```python
from magic_viewer.spec_kit_integration import SpecKitLabel
```

**Class Definition:**
```python
class SpecKitLabel(QLabel):
    """Spec Kit-styled label component"""
    
    def __init__(self, text, style="body"):
        super().__init__(text)
        self.setFont(SpecKitTheme.get_font(style))
```

**Usage Example:**
```python
from PySide6.QtWidgets import QVBoxLayout
from magic_viewer.spec_kit_integration import SpecKitLabel

# Create layout
layout = QVBoxLayout()

# Create labels with different styles
title = SpecKitLabel("Magic Viewer", "display")
heading = SpecKitLabel("View Presets", "heading")
subheading = SpecKitLabel("Select Preset", "subheading")
body = SpecKitLabel("This is body text", "body")
small = SpecKitLabel("This is small text", "small")

# Add to layout
layout.addWidget(title)
layout.addWidget(heading)
layout.addWidget(subheading)
layout.addWidget(body)
layout.addWidget(small)
```

---

### 4. SpecKitCard - Container Component

**Location:** `magic_viewer/spec_kit_integration.py`

**Import:**
```python
from magic_viewer.spec_kit_integration import SpecKitCard
```

**Class Definition:**
```python
class SpecKitCard(QWidget):
    """Spec Kit-styled card component"""
    
    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout()
        # ...
    
    def add_widget(self, widget):
        """Add widget to card"""
        self.layout.addWidget(widget)
```

**Usage Example:**
```python
from magic_viewer.spec_kit_integration import SpecKitCard, SpecKitButton

# Create card
tools_card = SpecKitCard("Tools")

# Create buttons
clip_btn = SpecKitButton("➕ Add Clipping")
snap_btn = SpecKitButton("📸 Snapshot")

# Add widgets to card
tools_card.add_widget(clip_btn)
tools_card.add_widget(snap_btn)

# Add to layout
layout.addWidget(tools_card)
```

---

### 5. MagicViewerUI - Main UI Window

**Location:** `magic_viewer/ui_layout.py`

**Import:**
```python
from magic_viewer.ui_layout import MagicViewerUI
```

**Usage Example:**
```python
from PySide6.QtWidgets import QApplication
from magic_viewer.ui_layout import MagicViewerUI
import sys

# Create application
app = QApplication(sys.argv)

# Create main window
ui = MagicViewerUI()
ui.show()

# Run
sys.exit(app.exec())
```

---

## 📝 Part 4: Complete Integration Example

Here's how to use multiple modules together:

```python
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from magic_viewer.viewer_core import ViewerCore
from magic_viewer.view_presets import ViewPresets
from magic_viewer.loader import FileLoader
from magic_viewer.session_state import SessionState
from magic_viewer.slice_nodes import SliceNode, SliceNodeManager
from magic_viewer.clipping import ClippingTool
from magic_viewer.spec_kit_integration import (
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard,
    SpecKitTheme
)
import sys

class MyMagicViewer(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Initialize components
        self.viewer = ViewerCore()
        self.session = SessionState()
        self.clipping = ClippingTool(self.viewer)
        self.slice_manager = SliceNodeManager()
        
        # Setup UI
        self.setup_ui()
        
    def setup_ui(self):
        """Setup user interface"""
        self.setWindowTitle("Magic Viewer")
        self.setGeometry(100, 100, 1400, 900)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # Add title
        title = SpecKitLabel("Magic Viewer", style="heading")
        layout.addWidget(title)
        
        # Create file operations card
        file_card = SpecKitCard("File Operations")
        
        load_btn = SpecKitButton("📁 Load Volume")
        load_btn.clicked.connect(self.load_volume)
        file_card.add_widget(load_btn)
        
        save_btn = SpecKitButton("💾 Save Session")
        save_btn.clicked.connect(self.save_session)
        file_card.add_widget(save_btn)
        
        layout.addWidget(file_card)
        
        # Create preset card
        preset_card = SpecKitCard("View Presets")
        
        presets = ViewPresets.get_all()
        for preset in presets:
            preset_btn = SpecKitButton(f"🎯 {preset['name']}")
            preset_card.add_widget(preset_btn)
        
        layout.addWidget(preset_card)
        
        # Apply theme
        self.setStyleSheet(SpecKitTheme.get_stylesheet())
        
        central_widget.setLayout(layout)
    
    def load_volume(self):
        """Load volume file"""
        filepath = "patient_volume.nrrd"
        volume_data = FileLoader.load_volume(filepath)
        self.session.volume_path = filepath
    
    def save_session(self):
        """Save current session"""
        self.session.session_name = "My Session"
        self.session.save_session("session.magic_session.json")

# Run application
if __name__ == "__main__":
    app = QApplication(sys.argv)
    viewer = MyMagicViewer()
    viewer.show()
    sys.exit(app.exec())
```

---

## 🎓 Part 5: Quick Reference Table

| Module | Class/Function | Purpose | Example |
|--------|---|---|---|
| viewer_core | ViewerCore | 3D volume rendering | `viewer = ViewerCore()` |
| view_presets | ViewPresets | Visualization presets | `ViewPresets.BONE` |
| clipping | ClippingTool | Clipping operations | `ClippingTool(viewer)` |
| slice_nodes | SliceNode | Slice bookmarks | `SliceNode("label")` |
| slice_nodes | SliceNodeManager | Manage slices | `SliceNodeManager()` |
| loader | FileLoader | Load files | `FileLoader.load_volume()` |
| file_io | FileIO | Export functions | `FileIO.export_screenshot()` |
| session_state | SessionState | Session management | `SessionState()` |
| camera_manager | CameraManager | Camera control | `CameraManager()` |
| library_browser | LibraryBrowser | File browser | `LibraryBrowser()` |
| snapshot | Snapshot | Screenshots | `Snapshot(plotter)` |
| spec_kit_integration | SpecKitTheme | Theme management | `SpecKitTheme.get_color()` |
| spec_kit_integration | SpecKitButton | Styled button | `SpecKitButton("text")` |
| spec_kit_integration | SpecKitLabel | Styled label | `SpecKitLabel("text")` |
| spec_kit_integration | SpecKitCard | Card container | `SpecKitCard("title")` |
| ui_layout | MagicViewerUI | Main window | `MagicViewerUI()` |

---

## ✅ Common Patterns

### Pattern 1: Load & Display Volume
```python
from magic_viewer.loader import FileLoader
from magic_viewer.viewer_core import ViewerCore

volume = FileLoader.load_volume("scan.nrrd")
viewer = ViewerCore()
viewer.load_volume("scan.nrrd")
viewer.render()
```

### Pattern 2: Apply Preset
```python
from magic_viewer.view_presets import ViewPresets

bone_settings = ViewPresets.BONE
window_level = bone_settings["window_level"]
window_width = bone_settings["window_width"]
```

### Pattern 3: Save Session
```python
from magic_viewer.session_state import SessionState

session = SessionState()
session.session_name = "Patient Visit"
session.volume_path = "volume.nrrd"
session.save_session("session.magic_session.json")
```

### Pattern 4: Create UI with Components
```python
from magic_viewer.spec_kit_integration import (
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard,
    SpecKitTheme
)

card = SpecKitCard("Section")
card.add_widget(SpecKitLabel("Title", "heading"))
card.add_widget(SpecKitButton("Action"))
```

---

**This guide covers all modules and how to reference them in your code!**

