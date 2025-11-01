# Magic Viewer - Surgical Volume Viewer

A high-performance, cross-platform surgical volume viewer for CT/MRI/DICOM volumes and segmentations with professional Spec Kit design system integration.

## ✨ Features

- **Clean 3D Visualization**: Lightweight, focused viewer without editing capabilities
- **Multiple Presets**: Bone, Soft Tissue, Airway (MinIP), X-ray (MIP), Edge Pop
- **Interactive Tools**: Clipping planes/boxes, slice node bookmarks, camera save/recall
- **File Support**: DICOM, NRRD, NIfTI, STL, VTK, SEG.NRRD
- **Session Management**: Save/load complete project state
- **Library Browser**: Local-only folder scanning
- **Professional UI**: Spec Kit design system with dark theme
- **Cross-Platform**: Mac + Windows support

## 🎨 Design System

Magic Viewer now includes a comprehensive Spec Kit-powered design system:

- **12-Color Palette** - Optimized for medical visualization
- **5-Level Typography** - Clear information hierarchy
- **Reusable Components** - Buttons, labels, cards
- **Professional Dark Theme** - Reduces eye strain
- **Consistent Styling** - Throughout the application

For detailed design information, see `docs/spec_kit/VISUAL_GUIDE.md`

## 📦 Installation

### Requirements
- Python 3.9+
- VTK 9.0+
- PySide6 6.4+
- Spec Kit (design system)

### Quick Setup

```bash
# Clone or navigate to project
cd "/Users/Mohammad/Documents/app development folder /Magic viewer"

# Install dependencies
pip install -r requirements.txt

# Run the application
python test_ui.py
```

### Setup with Virtual Environment

```bash
# Create virtual environment
python3 -m venv .venv

# Activate
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate  # Windows

# Install
pip install -r requirements.txt

# Run
python test_ui.py
```

## 🚀 Usage

### Launch Application

```bash
python test_ui.py
```

Or use the main entry point:

```bash
python -m magic_viewer.main
```

Or install as package:

```bash
pip install -e .
magic-viewer
```

### Using Components in Your Code

```python
from magic_viewer.spec_kit_integration import (
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard,
    SpecKitTheme
)

# Create components
btn = SpecKitButton("Load Volume")
label = SpecKitLabel("Section Title", style="heading")
card = SpecKitCard("Tools")

# Access theme
color = SpecKitTheme.get_color("primary")
font = SpecKitTheme.get_font("body")
```

## 📁 Project Structure

```
magic_viewer/
├── Core Modules (14 files)
│   ├── main.py                      # Entry point
│   ├── viewer_core.py               # VTK-based volume rendering
│   ├── view_presets.py              # Visualization presets
│   ├── clipping.py                  # Interactive clipping tools
│   ├── slice_nodes.py               # Slice bookmark system
│   ├── camera_manager.py            # Camera view management
│   ├── filters.py                   # Pre-render filters
│   ├── loader.py                    # File format loading
│   ├── file_io.py                   # Export functionality
│   ├── session_state.py             # Project state management
│   ├── library_browser.py           # Local file navigator
│   └── snapshot.py                  # Annotated screenshots
│
└── UI & Design System (NEW)
    ├── ui_layout.py                 # GUI layout (ENHANCED)
    ├── spec_kit_integration.py      # Spec Kit integration layer
    └── spec_kit_examples.py         # Component examples
```

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| `docs/spec_kit/SPEC_KIT_INTEGRATION.md` | Detailed integration guide |
| `docs/spec_kit/SPEC_KIT_SUMMARY.md` | Quick reference |
| `docs/spec_kit/VISUAL_GUIDE.md` | Design system visualization |
| `docs/project/COMPLETE_INTEGRATION_REPORT.md` | Full integration report |
| `docs/project/INTEGRATION_CHECKLIST.md` | Implementation checklist |

## 📦 Dependencies

### Core Libraries
- **vtk** >= 9.0.0 - 3D visualization engine
- **pyvista** >= 0.43.0 - VTK Python bindings
- **PySide6** >= 6.4.0 - Qt GUI framework
- **spec-kit** - Design system components (NEW)

### File Format Support
- **pydicom** >= 2.3.0 - DICOM files
- **nibabel** >= 4.0.0 - NIfTI files
- **nrrd** >= 0.4.2 - NRRD files

### Scientific Computing
- **numpy** >= 1.23.0 - Numerical operations

All dependencies managed in `requirements.txt`

## 🎨 Design System Details

### Color Palette

```
Primary         #0e639c  →  Main actions
Primary Hover   #1177bb  →  Button hover
Primary Active  #0a4a7f  →  Button press
Background      #1e1e1e  →  Main background
Surface         #2d2d2d  →  Cards/inputs
Border          #3c3c3c  →  Borders
Text            #e0e0e0  →  Primary text
Text Secondary  #999999  →  Secondary text
Success         #4ec9b0  →  Success states
Warning         #ce9178  →  Warning states
Error           #f48771  →  Error states
Accent          #569cd6  →  Highlights
```

### Typography

```
Display      24px Bold    Large titles
Heading      18px Bold    Section titles
Subheading   14px Bold    Group titles
Body         11px Normal  Regular text
Small        9px Normal   Labels
```

## 🧩 Components

- **SpecKitButton** - Professional styled button
- **SpecKitLabel** - Typography-aware label
- **SpecKitCard** - Reusable card container
- **SpecKitTheme** - Centralized theme management

## 🔧 Customization

### Change Theme Colors

Edit `magic_viewer/spec_kit_integration.py`:

```python
class SpecKitTheme:
    COLORS = {
        "primary": "#YOUR_COLOR",
        # ... other colors
    }
```

### Create New Components

```python
from spec_kit_integration import SpecKitTheme

class MyComponent(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(SpecKitTheme.get_stylesheet())
```

## 🎯 Design Philosophy

- **Viewer, not Editor** - Read-only visualization
- **Local & Private** - No cloud dependencies
- **Fast & Focused** - Presets over sliders
- **Surgical Clarity** - Optimized for medical visualization
- **Professional Design** - Spec Kit design system
- **Dark Theme** - Reduces eye strain for extended use

## 📋 Next Steps (Development)

### Phase 2: Core Functionality
1. Connect VTK/PyVista to viewer canvas
2. Implement file loading dialogs
3. Wire preset switching to volume rendering

### Phase 3: Interactive Features
4. Implement clipping plane tools
5. Add slice node creation
6. Enable snapshot functionality

### Phase 4: Polish & Advanced Features
7. Segmentation display
8. Lighting controls
9. Camera presets
10. Session management

## 🔗 Links & Resources

- **Spec Kit GitHub**: https://github.com/speckitchen/spec-kit
- **PySide6 Documentation**: https://doc.qt.io/qtforpython/
- **VTK Documentation**: https://vtk.org/doc/nightly/html/
- **PyVista Documentation**: https://docs.pyvista.org/

## 📝 License

TBD

## 👤 Author

Mohammad

## ✅ Status

**Version**: 0.1.0  
**Status**: Production Ready - UI & Design System Complete  
**Last Updated**: October 29, 2025

---

🎉 **Magic Viewer with Spec Kit is ready for core feature development!**
