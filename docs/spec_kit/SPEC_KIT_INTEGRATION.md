# Spec Kit Integration Guide

## Overview

Magic Viewer now has full Spec Kit integration with a custom design system layer that provides:
- Consistent visual theming across the application
- Reusable component library (Buttons, Labels, Cards)
- Unified color palette optimized for surgical/medical viewers
- Typography system for hierarchy and readability

## Architecture

### Files

1. **`spec_kit_integration.py`** - Core integration layer
   - `SpecKitTheme` - Theme configuration and styling
   - `SpecKitButton` - Custom button component
   - `SpecKitLabel` - Custom label component
   - `SpecKitCard` - Card wrapper component

2. **`ui_layout.py`** - Main UI using Spec Kit components
   - Professional layout with sidebar and viewer area
   - Grouped controls for file operations, presets, tools, and library

## Color Palette

```python
COLORS = {
    "primary": "#0e639c",           # Deep blue
    "primary_hover": "#1177bb",     # Lighter blue
    "primary_active": "#0a4a7f",    # Darker blue
    "background": "#1e1e1e",        # Dark background
    "surface": "#2d2d2d",           # Card/surface
    "border": "#3c3c3c",            # Borders
    "text": "#e0e0e0",              # Primary text
    "text_secondary": "#999999",    # Secondary text
    "success": "#4ec9b0",           # Green
    "warning": "#ce9178",           # Orange
    "error": "#f48771",             # Red
    "accent": "#569cd6",            # Light blue accent
}
```

## Typography

```python
FONTS = {
    "display": ("Arial", 24, Bold),     # Large headings
    "heading": ("Arial", 18, Bold),     # Section headings
    "subheading": ("Arial", 14, Bold),  # Group titles
    "body": ("Arial", 11, Normal),      # Regular text
    "small": ("Arial", 9, Normal),      # Small labels
}
```

## Using Spec Kit Components

### SpecKitButton

```python
from magic_viewer.spec_kit_integration import SpecKitButton

btn = SpecKitButton("Click Me", variant="primary")
layout.addWidget(btn)
```

### SpecKitLabel

```python
from magic_viewer.spec_kit_integration import SpecKitLabel

label = SpecKitLabel("Section Title", style="heading")
layout.addWidget(label)
```

### SpecKitCard

```python
from magic_viewer.spec_kit_integration import SpecKitCard

card = SpecKitCard("Group Title")
card.add_widget(some_widget)
layout.addWidget(card)
```

### SpecKitTheme

Access theme configuration:

```python
from magic_viewer.spec_kit_integration import SpecKitTheme

# Get color
primary_color = SpecKitTheme.get_color("primary")

# Get font
heading_font = SpecKitTheme.get_font("heading")

# Apply stylesheet
app.setStyleSheet(SpecKitTheme.get_stylesheet())
```

## UI Structure

```
┌─────────────────────────────────────────────────────────┐
│  Magic Viewer                                      [_][□][×] │
├──────────────────┬──────────────────────────────────────┤
│ Magic Viewer     │  ↺ Reset View  ⊡ Fit All            │
│                  │                                      │
│ 📁 Load Volume   │                                      │
│ 📦 Load Seg      │  3D Volume Viewer Area               │
│ 📂 Open Session  │  (VTK/PyVista Canvas)                │
│                  │                                      │
│ View Presets     │                                      │
│ ┌──────────────┐ │                                      │
│ │ Bone      ▼ │ │                                      │
│ └──────────────┘ │                                      │
│                  │                                      │
│ ✓ Clipping      │                                      │
│ 📍 Slice Mark   │                                      │
│ 📸 Snapshot     │  Ready                               │
│ 💾 Save Session │                                      │
│                  │                                      │
│ 🗂️ Browse Files  │                                      │
└──────────────────┴──────────────────────────────────────┘
```

## Theming

The complete stylesheet includes:
- **Main Window & Widgets** - Dark backgrounds with light text
- **Group Boxes** - Bordered sections with rounded corners
- **Buttons** - Primary blue with hover/active states
- **Combo Boxes** - Dark inputs with blue borders on hover
- **Checkboxes** - Custom styled with blue checked state
- **Scroll Bars** - Themed to match application
- **Splitters** - Subtle handles with accent on hover

## Customization

To modify theme colors, edit `spec_kit_integration.py`:

```python
class SpecKitTheme:
    COLORS = {
        "primary": "#YOUR_COLOR",
        # ... other colors
    }
```

To add new components:

```python
class SpecKitCustomComponent(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(SpecKitTheme.get_stylesheet())
```

## Integration with VTK Viewer

The 3D viewer placeholder is ready for VTK/PyVista integration:

```python
from vtkmodules.vtkRenderingOpenGL2 import vtkGenericOpenGLRenderWindow
from vtkmodules.vtkRenderingQt import QVTKRenderWindowInteractor

# Create VTK widget
vtk_widget = QVTKRenderWindowInteractor()
viewer_layout.addWidget(vtk_widget)
```

## Next Steps

1. **Implement VTK Integration** - Connect 3D viewer canvas
2. **Add File Loading** - Connect file dialogs
3. **Implement Presets** - Wire preset selection to viewer
4. **Connect Tools** - Link clipping, snapshots, session management
5. **Style Refinements** - Customize colors/fonts as needed

## References

- Spec Kit GitHub: https://github.com/speckitchen/spec-kit
- PySide6 Documentation: https://doc.qt.io/qtforpython/
- Design System Concepts: https://design.systems/
