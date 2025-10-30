# Code Reference - Quick Cheat Sheet

## 🚀 Quick Import Reference

### Most Common Imports

```python
# Core Viewer
from magic_viewer.viewer_core import ViewerCore

# Presets
from magic_viewer.view_presets import ViewPresets

# File Loading
from magic_viewer.loader import FileLoader

# Session Management
from magic_viewer.session_state import SessionState

# UI Components
from magic_viewer.spec_kit_integration import (
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard,
    SpecKitTheme
)

# Main UI
from magic_viewer.ui_layout import MagicViewerUI
```

---

## 📚 Module Overview

### 1️⃣ ViewerCore - Render 3D Volumes

```python
from magic_viewer.viewer_core import ViewerCore

viewer = ViewerCore()
viewer.load_volume("file.nrrd")
viewer.render()
```

**Methods:**
- `load_volume(filepath)` - Load volume file
- `load_segmentation(filepath)` - Load mesh/segmentation
- `render()` - Display the scene
- `clear()` - Clear all objects

---

### 2️⃣ ViewPresets - Built-in Presets

```python
from magic_viewer.view_presets import ViewPresets

# Access preset
preset = ViewPresets.BONE
print(preset["window_level"])  # 400
print(preset["name"])          # "Bone"

# Get all presets
all_presets = ViewPresets.get_all()
```

**Available Presets:**
- `BONE` - Bone window
- `SOFT_TISSUE` - Soft tissue window
- `AIRWAY` - Airway (MinIP)
- `XRAY` - X-ray (MIP)
- `EDGE_POP` - Edge pop enhancement

---

### 3️⃣ FileLoader - Multi-Format Loading

```python
from magic_viewer.loader import FileLoader

# Auto-detect format
volume = FileLoader.load_volume("scan.nrrd")
segmentation = FileLoader.load_segmentation("mesh.stl")

# Specific format
dicom = FileLoader.load_dicom("scan.dcm")
nifti = FileLoader.load_nifti("brain.nii.gz")
stl = FileLoader.load_stl("model.stl")
```

**Supported Formats:**
- **Volumes:** `.dcm`, `.nrrd`, `.nii`, `.nii.gz`
- **Segmentations:** `.stl`, `.vtk`, `.seg.nrrd`

---

### 4️⃣ SessionState - Save/Load Projects

```python
from magic_viewer.session_state import SessionState

# Create session
session = SessionState()
session.session_name = "Patient ABC"
session.volume_path = "scan.nrrd"
session.add_segmentation("tumor.stl")
session.active_preset = "Bone"

# Save
session.save_session("project.magic_session.json")

# Load
loaded = SessionState.load_session("project.magic_session.json")
```

**Attributes:**
- `session_name` - Project name
- `volume_path` - Main volume file
- `segmentations` - List of segmentation files
- `active_preset` - Currently active preset
- `camera_views` - Saved camera positions
- `slice_nodes` - Slice bookmarks

---

### 5️⃣ SliceNode - Bookmarks

```python
from magic_viewer.slice_nodes import SliceNode, SliceNodeManager

# Create node
node = SliceNode(
    label="Axial View",
    orientation="axial",
    position=(0, 0, 0)
)

# Manage nodes
manager = SliceNodeManager()
manager.add_node(node)
manager.toggle_visibility(0)
nodes = manager.get_all_nodes()
```

**Orientations:** `axial`, `coronal`, `sagittal`, `oblique`

---

### 6️⃣ ClippingTool - Interactive Clipping

```python
from magic_viewer.clipping import ClippingTool
from magic_viewer.viewer_core import ViewerCore

viewer = ViewerCore()
clipping = ClippingTool(viewer)

# Add clipping plane
clipping.add_clip_plane(
    position=(0, 0, 0),
    normal=(1, 0, 0)
)

# Add clipping box
clipping.add_clip_box(bounds=(-10, 10, -10, 10, -10, 10))

# Toggle visibility
clipping.toggle_clip_visibility(0)
```

---

### 7️⃣ UI Components - Styled Elements

```python
from magic_viewer.spec_kit_integration import (
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard,
    SpecKitTheme
)

# Button
btn = SpecKitButton("Load Volume")

# Label (with style)
title = SpecKitLabel("Magic Viewer", style="heading")
body = SpecKitLabel("Body text", style="body")

# Card (container)
card = SpecKitCard("Tools")
card.add_widget(btn)

# Theme
color = SpecKitTheme.get_color("primary")
font = SpecKitTheme.get_font("heading")
stylesheet = SpecKitTheme.get_stylesheet()
```

**Label Styles:** `display`, `heading`, `subheading`, `body`, `small`

**Colors:** `primary`, `primary_hover`, `primary_active`, `background`, `surface`, `border`, `text`, `text_secondary`, `success`, `warning`, `error`, `accent`

---

## 🔗 Import Patterns

### Pattern 1: Import Single Class
```python
from magic_viewer.viewer_core import ViewerCore
viewer = ViewerCore()
```

### Pattern 2: Import Multiple from Module
```python
from magic_viewer.slice_nodes import SliceNode, SliceNodeManager
node = SliceNode("label")
manager = SliceNodeManager()
```

### Pattern 3: Import Multiple Modules
```python
from magic_viewer import (
    viewer_core,
    view_presets,
    session_state
)
```

### Pattern 4: Import from Package (relative)
Inside `magic_viewer/ui_layout.py`:
```python
from .spec_kit_integration import SpecKitButton
from .viewer_core import ViewerCore
```

---

## 📋 Common Use Cases

### Use Case 1: Load and Display

```python
from magic_viewer.loader import FileLoader
from magic_viewer.viewer_core import ViewerCore
from magic_viewer.view_presets import ViewPresets

# Load volume
volume = FileLoader.load_volume("scan.nrrd")

# Create viewer
viewer = ViewerCore()
viewer.load_volume("scan.nrrd")

# Apply preset
bone_settings = ViewPresets.BONE

# Render
viewer.render()
```

### Use Case 2: Save Project

```python
from magic_viewer.session_state import SessionState
from magic_viewer.slice_nodes import SliceNode

session = SessionState()
session.session_name = "Patient A"
session.volume_path = "volume.nrrd"
session.add_segmentation("tumor.stl")

# Add bookmarks
node = SliceNode("Slice 1", "axial", (0, 0, 0))
session.add_slice_node(node)

# Save
session.save_session("project.json")
```

### Use Case 3: Create UI

```python
from magic_viewer.spec_kit_integration import (
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard
)
from PySide6.QtWidgets import QVBoxLayout

layout = QVBoxLayout()

# Title
title = SpecKitLabel("My App", style="heading")
layout.addWidget(title)

# Card with buttons
card = SpecKitCard("Actions")
load_btn = SpecKitButton("Load")
save_btn = SpecKitButton("Save")
card.add_widget(load_btn)
card.add_widget(save_btn)
layout.addWidget(card)
```

---

## ✅ Checklist: Before Using a Module

- [ ] Do I have the right import?
- [ ] Are dependencies installed?
- [ ] Do I understand the class/function signature?
- [ ] Am I handling return values correctly?
- [ ] Have I checked for required parameters?

---

## 🆘 Troubleshooting

### "ImportError: cannot import name..."
- Check spelling of module name
- Verify file exists in `magic_viewer/`
- Check Python path includes project root

### "ModuleNotFoundError: No module named..."
- Install dependencies: `pip install -r requirements.txt`
- Check you're in virtual environment

### "AttributeError: module has no attribute..."
- Check class/method exists in the module
- Verify correct capitalization
- Read the module's docstring

---

## 📖 For More Information

- Full reference: `CODE_REFERENCE_GUIDE.md`
- Integration guide: `SPEC_KIT_INTEGRATION.md`
- Visual guide: `VISUAL_GUIDE.md`
- Project index: `PROJECT_INDEX.md`

