# References Folder

This folder contains study materials, examples, and code references for Magic Viewer development.

**Purpose**: Study, learn, and adapt patterns from 3D Slicer, VTK examples, and other medical imaging projects.

## Structure

```
references/
├── slicer_vtk_rendering/
│   └── slicer_volume_render.py      # 3D Slicer VTK rendering patterns
├── vtk_transfer_functions/
│   ├── bone_tf.json                 # Bone preset transfer function
│   ├── soft_tf.json                 # Soft tissue preset
│   └── transfer_function_loader.py  # Load/apply transfer functions
├── pyvista_clip_plane/
│   └── pyvista_clip_plane_example.py # PyVista clipping example
└── ui_samples/
    ├── qt_sidebar_layout.py         # Qt sidebar layout pattern
    └── dark_theme.qss               # Dark theme stylesheet

```

## How to Use References

1. **Study** - Read through example code to understand patterns
2. **Understand** - Learn VTK/PyVista/Qt concepts
3. **Adapt** - Rewrite for Magic Viewer context
4. **Integrate** - Move working code to main modules

## Examples

### VTK Volume Rendering
- Learn from 3D Slicer's rendering logic
- Adapt for Magic Viewer presets
- Reference: `slicer_vtk_rendering/`

### Transfer Functions
- Study preset configurations
- Learn how to load/apply transfer functions
- Reference: `vtk_transfer_functions/`

### Clipping Planes
- Understand PyVista clipping API
- Implement interactive clipping
- Reference: `pyvista_clip_plane/`

### UI Layouts
- Study Qt/PySide6 patterns
- Reference sidebar implementation
- Reference: `ui_samples/`

## Notes

- These are **learning resources**, not production code
- Adapt code to fit Magic Viewer architecture
- Document what you learned from each reference
- Remove references once code is integrated into main modules

## Disclaimer

References may be sourced from:
- 3D Slicer (open source)
- PyVista documentation
- VTK examples
- Community projects

Always respect original licenses and give appropriate credit.
