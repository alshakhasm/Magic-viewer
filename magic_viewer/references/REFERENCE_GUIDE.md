# Reference Code Guide

How to create and use reference code in Magic Viewer development.

## What Goes in References?

✅ **Good for References**
- VTK rendering examples
- PyVista clipping demonstrations
- Qt/PySide6 layout patterns
- Transfer function configurations
- Shader examples
- 3D Slicer code patterns
- Medical imaging algorithms

❌ **NOT for References**
- Production code (use main modules instead)
- Complex business logic (belongs in core)
- UI state management (belongs in ui_layout.py)
- Final implementations (move to appropriate module)

## Workflow

### Step 1: Add Reference Code
```python
# magic_viewer/references/pyvista_clip_plane/example.py
# SOURCE: PyVista Documentation
# PURPOSE: Learn clipping plane implementation
# ADAPTED FOR: Magic Viewer clipping tool

from pyvista import Sphere
mesh = Sphere()
clipped = mesh.clip_box(bounds=(-1, 1, -1, 1, -1, 1))
```

### Step 2: Study & Document
```
WHY: Understand how PyVista handles clipping
LEARNED: 
  - clip_box() method with bounds parameter
  - Returns clipped mesh
  - Can be used for interactive clipping
```

### Step 3: Adapt to Magic Viewer
```python
# magic_viewer/clipping.py
class ClippingTool:
    def add_clip_box(self, bounds):
        """Add clip box - adapted from PyVista reference"""
        clipped_mesh = self.mesh.clip_box(bounds=bounds)
        return clipped_mesh
```

### Step 4: Remove Reference (after integration)
- Move working code to appropriate module
- Remove from references folder
- Keep one-liner link to reference if needed

## Reference Structure

```
references/
├── NAME/
│   ├── example.py              # Reference code
│   ├── README.md               # What this teaches
│   ├── LICENSE.txt             # Original license
│   └── notes.md                # What you learned
└── ...
```

## Creating a Reference

### 1. Create Directory
```bash
mkdir magic_viewer/references/my_feature
```

### 2. Add Code with Headers
```python
# SOURCE: [Where you got this from]
# LICENSE: [Original license]
# PURPOSE: [What this teaches]
# ADAPTED FOR: [Magic Viewer use case]

# Original code here...
```

### 3. Create README
```markdown
# Feature Name

## Source
[Where this came from]

## What It Teaches
[Key concepts and patterns]

## How to Adapt
[Steps to integrate into Magic Viewer]
```

### 4. Document Learning
```markdown
## What I Learned

- [Concept 1]
- [Concept 2]
- [Concept 3]

## Potential Adaptations

- [Idea 1]
- [Idea 2]
```

## Examples

### VTK Volume Rendering
```
references/slicer_vtk_rendering/
├── slicer_volume_render.py    # 3D Slicer rendering code
├── README.md                  # Explanation
└── notes.md                   # Learning notes
```

### PyVista Clipping
```
references/pyvista_clip_plane/
├── pyvista_clip_plane_example.py
├── README.md
└── notes.md
```

### Qt Layouts
```
references/ui_samples/
├── qt_sidebar_layout.py
├── dark_theme.qss
└── README.md
```

## Best Practices

1. **Give Credit**
   - Note original source
   - Include license information
   - Link to original if possible

2. **Document Learning**
   - Write why this pattern matters
   - Note what you learned
   - Document challenges

3. **Make Notes**
   - Comment confusing sections
   - Explain non-obvious patterns
   - Add your insights

4. **Stay Organized**
   - One reference per feature/topic
   - Clear naming conventions
   - Consistent structure

5. **Clean Up**
   - Remove references once integrated
   - Keep only learning resources
   - Archive old references if needed

## Tools for References

**For Code**
- Use .py for Python
- Use .json for configs
- Use .qss for Qt stylesheets

**For Documentation**
- Use .md for notes
- Use .txt for licenses
- Use .md for READMEs

**For Learning**
- Code comments
- Side-by-side comparisons
- Before/after examples

## Integration Process

```
Reference Code
    ↓
Study & Understand
    ↓
Document Learning
    ↓
Adapt for Magic Viewer
    ↓
Integrate into Module
    ↓
Test
    ↓
Remove/Archive Reference
    ↓
Done!
```

## Quality Checklist

Before using a reference:
- [ ] Code is well-commented
- [ ] Source is documented
- [ ] License is noted
- [ ] Purpose is clear
- [ ] Adaptation plan exists

Before removing reference:
- [ ] Code is integrated into main module
- [ ] Tests pass
- [ ] Documentation is updated
- [ ] No orphaned references remain

## Example: Bone Preset Transfer Function

```
references/vtk_transfer_functions/
├── bone_tf.json              # Bone preset config
├── transfer_function_loader.py
├── README.md
└── notes.md
```

**README.md**
```markdown
# Bone Preset Transfer Function

## What This Is
Configuration for VTK volume rendering with bone visualization preset.

## Learning Goals
- Understand transfer function concepts
- Learn how to apply transfer functions in VTK
- Implement Magic Viewer bone preset

## How to Use
1. Load bone_tf.json
2. Apply to volume using VTK mapper
3. Adjust values for different materials
```

## References

- 3D Slicer GitHub: https://github.com/Slicer/Slicer
- PyVista Documentation: https://docs.pyvista.org
- VTK Examples: https://examples.vtk.org
- PySide6 Documentation: https://doc.qt.io/qtforpython/

---

**Remember**: References are for learning, main modules are for production!
