# Code References - Complete Documentation

## 📑 All Reference Documents

Here's where to find code references:

### Quick References (Start Here!)
1. **CODE_QUICK_REFERENCE.md** - One-page quick reference
2. **CODE_EXAMPLES.md** - Working code examples

### Detailed References
3. **CODE_REFERENCE_GUIDE.md** - Complete module guide
4. **PROJECT_INDEX.md** - Project structure index

### API & Integration
5. **SPEC_KIT_INTEGRATION.md** - Spec Kit components
6. **VISUAL_GUIDE.md** - Design system visuals

---

## 🎯 Quick Navigation

**I want to...**

| Task | Document | Location |
|------|----------|----------|
| See a quick cheat sheet | CODE_QUICK_REFERENCE.md | Line 1-150 |
| Look at working code | CODE_EXAMPLES.md | Line 1+ |
| Learn module API | CODE_REFERENCE_GUIDE.md | Part 2 |
| Understand imports | CODE_REFERENCE_GUIDE.md | Part 1 |
| See project structure | PROJECT_INDEX.md | Module Structure |
| Find UI components | SPEC_KIT_INTEGRATION.md | All sections |

---

## 📦 Module Reference by Purpose

### Data Loading
```python
from magic_viewer.loader import FileLoader

# Load any supported format
volume = FileLoader.load_volume("file.nrrd")
mesh = FileLoader.load_segmentation("file.stl")
```
**See:** CODE_REFERENCE_GUIDE.md - Part 2, Section 5

### 3D Visualization
```python
from magic_viewer.viewer_core import ViewerCore

viewer = ViewerCore()
viewer.load_volume("volume.nrrd")
viewer.render()
```
**See:** CODE_REFERENCE_GUIDE.md - Part 2, Section 1

### Presets & Settings
```python
from magic_viewer.view_presets import ViewPresets

preset = ViewPresets.BONE
settings = ViewPresets.get_all()
```
**See:** CODE_REFERENCE_GUIDE.md - Part 2, Section 2

### Clipping Tools
```python
from magic_viewer.clipping import ClippingTool

clipping = ClippingTool(viewer)
clipping.add_clip_plane((0,0,0), (1,0,0))
```
**See:** CODE_REFERENCE_GUIDE.md - Part 2, Section 3

### Slice Bookmarks
```python
from magic_viewer.slice_nodes import SliceNode, SliceNodeManager

manager = SliceNodeManager()
node = SliceNode("Label", "axial", (0,0,0))
manager.add_node(node)
```
**See:** CODE_REFERENCE_GUIDE.md - Part 2, Section 4

### Session Management
```python
from magic_viewer.session_state import SessionState

session = SessionState()
session.session_name = "Patient"
session.save_session("file.json")
```
**See:** CODE_REFERENCE_GUIDE.md - Part 2, Section 6

### UI Components
```python
from magic_viewer.spec_kit_integration import (
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard,
    SpecKitTheme
)
```
**See:** CODE_REFERENCE_GUIDE.md - Part 3

---

## 🔍 Method & Class Reference

### All Classes

| Module | Class | Methods |
|--------|-------|---------|
| viewer_core | ViewerCore | load_volume(), load_segmentation(), render(), clear() |
| view_presets | ViewPresets | get_all() |
| clipping | ClippingTool | add_clip_plane(), add_clip_box(), remove_clip_plane(), toggle_clip_visibility() |
| slice_nodes | SliceNode | to_dict(), from_dict() |
| slice_nodes | SliceNodeManager | add_node(), remove_node(), toggle_visibility(), get_all_nodes() |
| loader | FileLoader | load_volume(), load_segmentation(), load_dicom(), load_nrrd(), load_nifti(), load_stl() |
| file_io | FileIO | export_screenshot(), export_stl(), export_vtk() |
| session_state | SessionState | add_segmentation(), add_slice_node(), save_session(), load_session() |
| camera_manager | CameraManager | save_view(), load_view(), delete_view(), get_all_views() |
| library_browser | LibraryBrowser | scan_directory(), get_files_by_type(), get_recent_files() |
| snapshot | Snapshot | take_snapshot(), get_all_snapshots() |
| spec_kit_integration | SpecKitTheme | get_color(), get_font(), get_stylesheet() |
| spec_kit_integration | SpecKitButton | (inherits from QPushButton) |
| spec_kit_integration | SpecKitLabel | (inherits from QLabel) |
| spec_kit_integration | SpecKitCard | add_widget() |
| ui_layout | MagicViewerUI | (main window) |

---

## 🧩 Component Quick Links

### UI Components
- **SpecKitButton** - Styled button → CODE_REFERENCE_GUIDE.md Part 3, Section 2
- **SpecKitLabel** - Styled label → CODE_REFERENCE_GUIDE.md Part 3, Section 3
- **SpecKitCard** - Container → CODE_REFERENCE_GUIDE.md Part 3, Section 4
- **SpecKitTheme** - Theme system → CODE_REFERENCE_GUIDE.md Part 3, Section 1

### Data Classes
- **SliceNode** - Bookmark representation → CODE_REFERENCE_GUIDE.md Part 2, Section 4
- **SessionState** - Project state → CODE_REFERENCE_GUIDE.md Part 2, Section 6
- **ViewerCore** - 3D viewer → CODE_REFERENCE_GUIDE.md Part 2, Section 1

---

## 💻 Common Code Patterns

### Pattern 1: Load and Display
```python
from magic_viewer.loader import FileLoader
from magic_viewer.viewer_core import ViewerCore

volume = FileLoader.load_volume("scan.nrrd")
viewer = ViewerCore()
viewer.load_volume("scan.nrrd")
viewer.render()
```
**See:** CODE_REFERENCE_GUIDE.md - Part 5, Pattern 1

### Pattern 2: Apply Preset
```python
from magic_viewer.view_presets import ViewPresets

preset = ViewPresets.BONE
level = preset["window_level"]
width = preset["window_width"]
```
**See:** CODE_REFERENCE_GUIDE.md - Part 5, Pattern 2

### Pattern 3: Save Project
```python
from magic_viewer.session_state import SessionState

session = SessionState()
session.session_name = "Patient"
session.volume_path = "volume.nrrd"
session.save_session("project.json")
```
**See:** CODE_REFERENCE_GUIDE.md - Part 5, Pattern 3

### Pattern 4: Create UI
```python
from magic_viewer.spec_kit_integration import (
    SpecKitButton, SpecKitLabel, SpecKitCard
)

card = SpecKitCard("Section")
card.add_widget(SpecKitLabel("Title", "heading"))
card.add_widget(SpecKitButton("Action"))
```
**See:** CODE_REFERENCE_GUIDE.md - Part 5, Pattern 4

---

## 📚 Reference by File Type

### Loading Data
**File:** magic_viewer/loader.py
**Key Class:** FileLoader
**Doc:** CODE_REFERENCE_GUIDE.md Part 2 Section 5
**Example:** CODE_EXAMPLES.md Example 2

### 3D Rendering
**File:** magic_viewer/viewer_core.py
**Key Class:** ViewerCore
**Doc:** CODE_REFERENCE_GUIDE.md Part 2 Section 1
**Example:** CODE_EXAMPLES.md Example 2

### UI Components
**File:** magic_viewer/spec_kit_integration.py
**Key Classes:** SpecKitButton, SpecKitLabel, SpecKitCard, SpecKitTheme
**Doc:** CODE_REFERENCE_GUIDE.md Part 3
**Example:** CODE_EXAMPLES.md Example 4

### Session Management
**File:** magic_viewer/session_state.py
**Key Class:** SessionState
**Doc:** CODE_REFERENCE_GUIDE.md Part 2 Section 6
**Example:** CODE_EXAMPLES.md Example 3

### Bookmarks
**File:** magic_viewer/slice_nodes.py
**Key Classes:** SliceNode, SliceNodeManager
**Doc:** CODE_REFERENCE_GUIDE.md Part 2 Section 4
**Example:** CODE_EXAMPLES.md Example 5

### Clipping
**File:** magic_viewer/clipping.py
**Key Class:** ClippingTool
**Doc:** CODE_REFERENCE_GUIDE.md Part 2 Section 3
**Example:** CODE_EXAMPLES.md Example 7

---

## 🔗 Import Statements

### All Major Imports
```python
# Data & Core
from magic_viewer.loader import FileLoader
from magic_viewer.viewer_core import ViewerCore
from magic_viewer.view_presets import ViewPresets

# Tools
from magic_viewer.clipping import ClippingTool
from magic_viewer.slice_nodes import SliceNode, SliceNodeManager
from magic_viewer.camera_manager import CameraManager
from magic_viewer.filters import FilterEngine

# Project
from magic_viewer.session_state import SessionState
from magic_viewer.file_io import FileIO
from magic_viewer.library_browser import LibraryBrowser
from magic_viewer.snapshot import Snapshot

# UI
from magic_viewer.spec_kit_integration import (
    SpecKitTheme,
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard
)
from magic_viewer.ui_layout import MagicViewerUI
```

---

## ✅ Troubleshooting Reference

### Common Errors

**ImportError: cannot import name...**
- Check spelling
- Verify file exists
- See: CODE_REFERENCE_GUIDE.md Part 1

**AttributeError: module has no attribute...**
- Check method name
- Verify capitalization
- See: CODE_QUICK_REFERENCE.md Troubleshooting

**TypeError: function takes X arguments but Y given**
- Check method signature
- Review examples
- See: CODE_REFERENCE_GUIDE.md Part 4

**FileNotFoundError**
- Check file path
- Verify file exists
- See: CODE_EXAMPLES.md Example 2

---

## 🎓 Learning Path

1. **Start:** CODE_QUICK_REFERENCE.md
2. **Learn:** CODE_REFERENCE_GUIDE.md
3. **Practice:** CODE_EXAMPLES.md
4. **Reference:** CODE_REFERENCE_GUIDE.md as needed

---

## 📖 Full Documentation Files

### For Imports & Structure
- CODE_REFERENCE_GUIDE.md - Part 1

### For Module APIs
- CODE_REFERENCE_GUIDE.md - Part 2

### For UI Components
- CODE_REFERENCE_GUIDE.md - Part 3
- SPEC_KIT_INTEGRATION.md

### For Examples
- CODE_EXAMPLES.md (7 complete examples)

### For Quick Lookup
- CODE_QUICK_REFERENCE.md

### For Project Structure
- PROJECT_INDEX.md

---

## 🎯 Use Cases with References

**I want to load a DICOM file**
→ CODE_QUICK_REFERENCE.md Section 3
→ CODE_EXAMPLES.md Example 2

**I want to create a custom UI**
→ CODE_QUICK_REFERENCE.md Section 7
→ CODE_EXAMPLES.md Example 4

**I want to save a project**
→ CODE_QUICK_REFERENCE.md Section 4
→ CODE_EXAMPLES.md Example 3

**I want to understand imports**
→ CODE_REFERENCE_GUIDE.md Part 1
→ CODE_QUICK_REFERENCE.md Top section

**I want to see all available methods**
→ CODE_REFERENCE_GUIDE.md Part 2

**I want working code to copy**
→ CODE_EXAMPLES.md (7 examples)

**I want theme colors and fonts**
→ CODE_QUICK_REFERENCE.md Section 7
→ CODE_EXAMPLES.md Example 6

---

## 📊 Document Overview

| Document | Pages | Purpose | Start Reading |
|----------|-------|---------|---|
| CODE_QUICK_REFERENCE.md | ~150 | Quick lookup | Immediately |
| CODE_REFERENCE_GUIDE.md | ~300 | Detailed reference | After quick ref |
| CODE_EXAMPLES.md | ~350 | Working examples | When implementing |
| PROJECT_INDEX.md | ~100 | Project structure | For navigation |

---

## ✨ Key Takeaways

1. **Import what you need** - See CODE_REFERENCE_GUIDE.md Part 1
2. **Understand the API** - See CODE_REFERENCE_GUIDE.md Part 2
3. **Use UI components** - See CODE_REFERENCE_GUIDE.md Part 3
4. **Follow patterns** - See CODE_REFERENCE_GUIDE.md Part 5
5. **Copy examples** - See CODE_EXAMPLES.md
6. **Quick lookup** - See CODE_QUICK_REFERENCE.md

---

**All code references are complete and organized!**

Start with CODE_QUICK_REFERENCE.md for immediate help, or CODE_REFERENCE_GUIDE.md for detailed learning.

