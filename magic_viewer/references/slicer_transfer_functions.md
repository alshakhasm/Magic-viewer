# Slicer Transfer Functions - Reference Guide

## Overview

This document explains how 3D Slicer structures and implements transfer functions for medical volume rendering. Study this to understand best practices for implementing `view_presets.py` in Magic Viewer.

**SOURCE:** 3D Slicer Architecture Documentation
**LICENSE:** Creative Commons (Free to reference and learn)
**PURPOSE:** Learn transfer function patterns before implementing presets

---

## What Are Transfer Functions?

Transfer functions map scalar values (like Hounsfield units in CT) to visual properties:

### 1. **Color Transfer Function (CTF)**
Maps scalar value → RGB color

```
Scalar: 200   →   Color: (255, 128, 64)  [Orange for bone]
Scalar: 100   →   Color: (200, 200, 100) [Yellowish for soft tissue]
Scalar: 0     →   Color: (0, 0, 0)       [Black for air]
```

### 2. **Opacity Transfer Function (OTF)**
Maps scalar value → opacity/transparency

```
Scalar: 200   →   Opacity: 1.0   [Fully opaque - bone is visible]
Scalar: 100   →   Opacity: 0.5   [Semi-transparent - soft tissue fades]
Scalar: 0     →   Opacity: 0.0   [Completely transparent - air hidden]
```

### 3. **Volume Properties**
Additional rendering parameters:

```
Window/Level (Brightness/Contrast):
  Window Width: 400   (Range of visible values)
  Window Level: 40    (Center of visible range)

Ambient/Diffuse/Specular (Lighting):
  Ambient: 0.3        (Overall brightness)
  Diffuse: 0.6        (Surface shading)
  Specular: 0.3       (Highlights)
```

---

## Slicer's Transfer Function Architecture

### File Structure in 3D Slicer

```
Slicer/
├── Modules/
│   └── Loadable/
│       └── Volumes/
│           ├── Logic/
│           │   └── vtkSlicerVolumesLogic.cxx
│           ├── MRML/
│           │   └── vtkMRMLVolumeDisplayNode.cxx
│           └── Resources/
│               └── VolumePresets.xml
├── Libs/
│   ├── MRML/
│   │   └── vtkMRMLVolumeRenderingDisplayNode.cxx
│   └── VolumeRendering/
│       ├── vtkVolumeRenderingFactory.cxx
│       └── presets/
│           ├── CT-Bone.json
│           ├── CT-Lung.json
│           └── ... (many presets)
```

### Key Classes

**`vtkMRMLVolumeRenderingDisplayNode`**
- Stores preset name and transfer function
- Manages property changes
- Observes updates

**`vtkMRMLVolumePropertyNode`**
- Holds color/opacity transfer functions
- Holds volume properties
- Serialized to scene file

**`vtkVolumeProperty`** (VTK class)
- Actual VTK rendering properties
- Independent ambient/diffuse/specular
- Interpolation type

---

## Preset Structure (Slicer Format)

### CT-Bone.json
```json
{
  "colorTransferFunction": [
    [0.0, [0, 0, 0]],           // Black for air
    [100.0, [0.5, 0.2, 0.1]],   // Brown for soft tissue
    [200.0, [1.0, 1.0, 0.8]],   // Light tan for bone
    [255.0, [1.0, 1.0, 1.0]]    // White for very dense
  ],
  "opacityTransferFunction": [
    [0.0, 0.0],                 // Transparent
    [100.0, 0.2],               // Mostly transparent
    [150.0, 0.5],               // Semi-opaque
    [255.0, 1.0]                // Fully opaque
  ],
  "volumeProperty": {
    "ambient": 0.3,
    "diffuse": 0.6,
    "specular": 0.3,
    "specularPower": 4.0,
    "interpolation": 1,         // 1=linear, 0=nearest neighbor
    "shade": 1,                 // 1=turn on shading
    "windowLevel": {
      "window": 400,
      "level": 40
    }
  }
}
```

### CT-Lung.json
```json
{
  "colorTransferFunction": [
    [0.0, [0, 0, 0]],           // Black
    [200.0, [0.2, 0.2, 0.8]],   // Blue for lung tissue
    [400.0, [0.8, 0.2, 0.2]],   // Red for blood vessels
    [1024.0, [1.0, 1.0, 1.0]]   // White for bone/metal
  ],
  "opacityTransferFunction": [
    [0.0, 0.0],                 // Air is transparent
    [200.0, 0.8],               // Lung tissue visible
    [400.0, 1.0],               // Blood vessels opaque
    [1024.0, 0.5]               // Bone semi-transparent
  ],
  ...similar volume properties...
}
```

---

## How Slicer Applies Presets

### Step 1: Load Preset File
```python
def load_preset(preset_name):
    # Load JSON file
    with open(f"presets/{preset_name}.json") as f:
        config = json.load(f)
    return config
```

### Step 2: Create VTK Transfer Functions
```python
def create_color_transfer_function(config):
    ctf = vtkColorTransferFunction()
    
    for scalar_value, rgb in config["colorTransferFunction"]:
        r, g, b = rgb
        ctf.AddRGBPoint(scalar_value, r, g, b)
    
    return ctf
```

### Step 3: Create Opacity Transfer Function
```python
def create_opacity_transfer_function(config):
    otf = vtkPiecewiseFunction()
    
    for scalar_value, opacity in config["opacityTransferFunction"]:
        otf.AddPoint(scalar_value, opacity)
    
    return otf
```

### Step 4: Apply to Volume
```python
def apply_preset(volume_actor, preset_config):
    volume_property = volume_actor.GetProperty()
    
    # Set transfer functions
    ctf = create_color_transfer_function(preset_config)
    otf = create_opacity_transfer_function(preset_config)
    
    volume_property.SetColor(ctf)
    volume_property.SetScalarOpacity(otf)
    
    # Set additional properties
    props = preset_config["volumeProperty"]
    volume_property.SetAmbient(props["ambient"])
    volume_property.SetDiffuse(props["diffuse"])
    volume_property.SetSpecular(props["specular"])
    volume_property.SetSpecularPower(props["specularPower"])
    volume_property.SetInterpolationTypeToLinear()
    volume_property.ShadeOn()
```

---

## Common Preset Definitions

### **Bone Preset**
- **Use Case:** CT imaging, orthopedic surgery
- **Color Strategy:** White/light tan for high values (bone)
- **Opacity:** Opaque for values > 150 HU
- **Characteristic:** Shows bone structure clearly, hides soft tissue

### **Lung Preset**
- **Use Case:** Chest CT, pulmonary nodule detection
- **Color Strategy:** Blue for lung tissue, white for trachea/vessels
- **Opacity:** High for lung range (200-600 HU)
- **Characteristic:** Shows lung detail, de-emphasizes bone

### **Liver Preset**
- **Use Case:** Abdominal CT, hepatic surgery
- **Color Strategy:** Red-brown for liver tissue
- **Opacity:** Opaque for liver HU range (60-120)
- **Characteristic:** Shows liver boundaries and lesions

### **Vessel Preset**
- **Use Case:** Angiography, vascular imaging
- **Color Strategy:** Bright color for vessels (white/yellow)
- **Opacity:** Opaque for vessel intensity
- **Characteristic:** Emphasizes vessels, hides surrounding tissue

### **X-ray Preset**
- **Use Case:** High contrast visualization
- **Color Strategy:** White for high density
- **Opacity:** Gradual increase with value
- **Characteristic:** Maximum intensity projection style

### **Edge Pop Preset**
- **Use Case:** Anatomical boundary detection
- **Color Strategy:** Gradient showing edges
- **Opacity:** High at boundaries, low elsewhere
- **Characteristic:** Shows structure boundaries clearly

---

## Slicer Window/Level Concept

Slicer uses Window/Level (like DICOM), not direct scalar ranges:

```
Window = Range of values to display
Level = Center of range

Visible Range = [Level - Window/2, Level + Window/2]

Example (Bone):
  Level = 40 HU
  Window = 400 HU
  Shows: [40 - 200, 40 + 200] = [-160, 240] HU
```

### Window/Level Values by Modality

```
CT Bone:        Level=40,   Window=400
CT Lung:        Level=-500, Window=1500
CT Abdomen:     Level=35,   Window=350
CT Brain:       Level=40,   Window=100
CT Angio:       Level=100,  Window=600
```

---

## Best Practices (From Slicer)

### 1. **Gradual Transitions**
```json
"colorTransferFunction": [
  [0.0, [0, 0, 0]],        // Start black
  [50.0, [0.2, 0.1, 0]],   // Gradual ramp up
  [100.0, [0.5, 0.3, 0.1]],
  [150.0, [0.8, 0.6, 0.3]],
  [200.0, [1.0, 0.9, 0.7]]  // End light
]
```
❌ **Bad:** Sudden color jumps
✅ **Good:** Smooth transitions

### 2. **Appropriate Opacity Ranges**
```json
"opacityTransferFunction": [
  [0.0, 0.0],       // Air completely transparent
  [50.0, 0.0],      // Keep transparent until relevant
  [100.0, 0.3],     // Fade in gradually
  [255.0, 1.0]      // Fully opaque at high values
]
```

### 3. **Symmetric Lighting**
```json
"volumeProperty": {
  "ambient": 0.3,      // 30% base light
  "diffuse": 0.6,      // 60% directional light
  "specular": 0.1      // 10% highlights
}
```

### 4. **Reasonable Specular Power**
```
specularPower: 4-8     // Smaller numbers = sharper highlights
specularPower: 1       // Very dull
specularPower: 100     // Too shiny
```

---

## Integration Strategy for Magic Viewer

### Current Status in Magic Viewer
```
view_presets.py - Skeleton exists, needs implementation
transfer_function_loader.py - Implementation guide in references/
bone_tf.json, soft_tf.json - Example configs in references/
```

### Implementation Steps

**Step 1: Create preset JSON files**
```
magic_viewer/view_presets/
  ├── bone.json
  ├── soft_tissue.json
  ├── airway.json
  ├── xray.json
  └── edge_pop.json
```

**Step 2: Implement preset application**
```python
# In view_presets.py
class BonePreset:
    def apply(self, volume_property):
        loader = TransferFunctionLoader()
        config = loader.load_from_json('view_presets/bone.json')
        ctf = loader.create_color_transfer_function(config)
        otf = loader.create_opacity_transfer_function(config)
        
        volume_property.SetColor(ctf)
        volume_property.SetScalarOpacity(otf)
```

**Step 3: Connect to UI**
```python
# In ui_layout.py preset combo box
def on_preset_changed(preset_name):
    preset = get_preset(preset_name)
    preset.apply(viewer_core.volume_property)
```

**Step 4: Extend with user presets**
```
User creates custom.json with their settings
Load and apply same way
Save to session file
```

---

## Slicer Preset Implementation Details

### Preset File Location in Slicer
```
/Applications/Slicer.app/Contents/Resources/Presets/VolumeRendering/
```

### Number of Presets in Slicer
- **Predefined:** 50+ built-in presets
- **User-defined:** Saved in MRML scene file
- **Export format:** JSON (same as we're using)

### How Slicer Stores Custom Presets
```xml
<!-- In MRML scene file -->
<VolumeProperty>
  <ColorFunction>
    <Point index="0" x="0" y="0" z="0"/>
    <Point index="1" x="100" y="0.5" z="0.2"/>
    ...
  </ColorFunction>
  <OpacityFunction>
    <Point index="0" x="0" y="0"/>
    ...
  </OpacityFunction>
</VolumeProperty>
```

We're using simpler JSON format, which is fine.

---

## Learning Checklist

Before implementing presets:

- [ ] Understand color transfer function (scalar → RGB)
- [ ] Understand opacity transfer function (scalar → opacity)
- [ ] Know window/level concept (DICOM standard)
- [ ] Understand volume properties (ambient/diffuse/specular)
- [ ] Study bone_tf.json structure
- [ ] Study transfer_function_loader.py usage
- [ ] Know how to create vtkColorTransferFunction
- [ ] Know how to create vtkPiecewiseFunction
- [ ] Understand when to use linear vs nearest-neighbor interpolation
- [ ] Know how to apply to vtkVolumeProperty

---

## References in Magic Viewer

- **transfer_function_loader.py** - Implementation guide
- **bone_tf.json** - Bone preset example
- **soft_tf.json** - Soft tissue preset example
- **view_presets.py** - Where to implement

## External References

- [VTK Color Transfer Function](https://examples.vtk.org)
- [3D Slicer Documentation](https://slicer.readthedocs.io)
- [DICOM Window/Level](https://en.wikipedia.org/wiki/Hounsfield_scale)
- [Volume Rendering Concepts](https://learnopengl.com)

---

## Quick Start: Create a New Preset

### 1. Find reference values (Slicer or DICOM)
```
For Bone:
  HU Range: -200 to 500
  Window: 400, Level: 40
  Color: White/tan
  Opacity: Ramped 0-1 across range
```

### 2. Create JSON file
```json
{
  "name": "CT-Bone",
  "colorTransferFunction": [ ... ],
  "opacityTransferFunction": [ ... ],
  "volumeProperty": { ... }
}
```

### 3. Test in viewer
```python
preset = BonePreset()
preset.apply(viewer.volume_property)
```

### 4. Refine parameters
- Adjust colors for better visualization
- Tune opacity range for visibility
- Fine-tune window/level

---

## Common Issues and Solutions

### Issue: All colors appear same
**Cause:** Opacity function too flat
**Fix:** Increase opacity range variation

### Issue: Artifacts or banding
**Cause:** Too few color points
**Fix:** Add more intermediate points in transfer function

### Issue: Structure not visible
**Cause:** Opacity too low in that range
**Fix:** Increase opacity values for target HU range

### Issue: Performance is slow
**Cause:** Too many points in transfer functions
**Fix:** Reduce to essential points (typically 5-10 per function)

---

**End of Reference Guide**

Last Updated: 2025
Source: 3D Slicer Documentation
