# 📖 EXPECTED USAGE GUIDE - Reference Code Integration

## Overview

This guide shows **exactly how** to use each reference file in the Magic Viewer application. Every reference includes code examples, integration points, and expected outcomes.

---

## 🎯 QUICK REFERENCE - WHERE TO USE EACH FILE

| Reference | Module | Purpose | Status |
|-----------|--------|---------|--------|
| `dicom_file_loader.py` | `loader.py` | Load DICOM series | ⏳ To Implement |
| `nifti_volume_loader.py` | `loader.py` | Load NIfTI volumes | ⏳ To Implement |
| `format_detection_router.py` | `loader.py` | Detect & route files | ⏳ To Implement |
| `vtk_rendering_pipeline.py` | `viewer_core.py` | VTK rendering setup | ⏳ To Implement |
| `medical_image_filters.py` | `filters.py` | Image processing | ⏳ To Implement |
| `transfer_function_loader.py` | `view_presets.py` | Apply presets | ⏳ To Implement |
| `vtk_slice_plane_interaction.py` | `slice_nodes.py` | Slice manipulation | ⏳ To Implement |
| `pyvista_clip_plane_example.py` | `clipping.py` | Clipping planes | ⏳ To Implement |
| `dark_theme.qss` | `ui_layout.py` | UI styling | ⏳ To Implement |
| `qt_sidebar_layout.py` | `ui_layout.py` | Sidebar structure | ⏳ To Implement |

---

## 📂 DETAILED USAGE BY MODULE

---

## 1️⃣ FILE I/O - `loader.py`

### Expected Workflow:
```
User clicks "Load File" 
  → File dialog opens 
    → User selects DICOM/NIfTI file
      → format_detection_router detects format
        → Dispatches to correct loader
          → File loaded into memory
            → Display in VTK viewer
```

### Usage 1: Import and Initialize Loaders

```python
# In loader.py - at the top
from references.file_io_loaders.format_detection_router import (
    FileFormatDetector,
    MedicalImageLoader,
    FileValidator
)
from references.file_io_loaders.dicom_file_loader import (
    DICOMSeriesHandler,
    DICOMMetadataExtractor
)
from references.file_io_loaders.nifti_volume_loader import (
    NiFTILoader,
    NiFTIMetadataExtractor
)


class VolumeLoader:
    """Enhanced loader using reference implementations"""
    
    def __init__(self):
        self.format_detector = FileFormatDetector()
        self.medical_loader = MedicalImageLoader()
        self.validator = FileValidator()
        self.volume_data = None
        self.metadata = None
```

### Usage 2: Load Files with Auto-Detection

```python
def load_volume(self, file_path):
    """
    Load volume from any medical format.
    Uses format_detection_router for auto-detection.
    """
    try:
        # Step 1: Validate file exists
        if not self.validator.validate(file_path):
            raise ValueError(f"Invalid file: {file_path}")
        
        # Step 2: Detect format (extension + magic bytes)
        detected_format = self.format_detector.detect_format(file_path)
        print(f"Detected format: {detected_format}")
        
        # Step 3: Load using unified interface
        # medical_loader automatically routes to correct handler
        self.volume_data = self.medical_loader.load(file_path)
        
        # Step 4: Extract metadata
        self.metadata = self._extract_metadata(file_path, detected_format)
        
        return True
        
    except Exception as e:
        print(f"Load error: {e}")
        return False
```

### Usage 3: DICOM-Specific Operations

```python
def load_dicom_series(self, directory_path):
    """
    Load DICOM series from directory.
    Uses DICOMSeriesHandler for proper slice ordering.
    """
    handler = DICOMSeriesHandler(directory_path)
    
    # Find all DICOM series in directory
    series_list = handler.find_series()
    
    if not series_list:
        print("No DICOM series found")
        return None
    
    # Load first series
    series_id = series_list[0]
    
    # Sort slices by location (CRITICAL for proper 3D reconstruction)
    handler.sort_by_slice_location(series_id)
    
    # Convert to numpy 3D volume
    volume_3d = handler.load_volume_as_numpy(series_id)
    
    # Extract patient and study metadata
    series_info = handler.get_series_info(series_id)
    print(f"Patient: {series_info['PatientName']}")
    print(f"Modality: {series_info['Modality']}")
    print(f"Slices: {series_info['NumberOfSlices']}")
    
    # Optional: Apply Window/Level (Hounsfield units for CT)
    windowed_volume = handler.apply_window_level(
        volume_3d, 
        window=400,  # CT typical window
        level=50     # CT typical level
    )
    
    self.volume_data = windowed_volume
    return windowed_volume
```

### Usage 4: NIfTI-Specific Operations

```python
def load_nifti_volume(self, file_path):
    """
    Load NIfTI volume.
    Uses NiFTILoader for neuroimaging format support.
    """
    loader = NiFTILoader(file_path)
    
    # Load volume (handles .nii and .nii.gz)
    volume = loader.load()
    
    # Reorient to RAS (Right-Anterior-Superior) standard
    # Critical for medical imaging coordinate consistency
    volume_ras = loader.reorient_to_ras()
    
    # Normalize intensity to 0-255 range
    volume_normalized = loader.normalize_intensity()
    
    # Resample to isotropic voxels (1mm x 1mm x 1mm)
    # Improves rendering quality
    volume_iso = loader.resample_to_isotropic()
    
    # Get voxel spacing and other metadata
    metadata = NiFTIMetadataExtractor(file_path)
    voxel_size = metadata.get_voxel_spacing()
    print(f"Voxel size: {voxel_size} mm")
    
    # Convert to VTK format for viewer
    vtk_image = loader.to_vtk_image()
    
    self.volume_data = vtk_image
    return vtk_image
```

### Usage 5: Error Handling & Validation

```python
def validate_and_load(self, file_path):
    """
    Safely load file with validation.
    """
    validator = FileValidator()
    
    # Pre-load validation (quick checks)
    validation_result = validator.validate(file_path)
    
    if not validation_result['valid']:
        errors = validation_result['errors']
        print(f"Validation errors: {errors}")
        return None
    
    # If validation passed, load
    return self.load_volume(file_path)
```

---

## 2️⃣ VTK RENDERING - `viewer_core.py`

### Expected Workflow:
```
Volume loaded
  → VTK pipeline created
    → Volume mapped to actor
      → Actor added to renderer
        → Renderer added to render window
          → Display with interactive controls
```

### Usage 1: Initialize VTK Pipeline

```python
# In viewer_core.py
from references.vtk_rendering.vtk_rendering_pipeline import (
    VTKVolumRenderingPipeline,
    CameraManager,
    LightingManager
)


class VTKViewer:
    """VTK-based volume viewer using reference pipeline"""
    
    def __init__(self):
        # Initialize complete rendering pipeline
        self.pipeline = VTKVolumRenderingPipeline()
        self.camera_manager = CameraManager(self.pipeline.renderer)
        self.lighting_manager = LightingManager(self.pipeline.renderer)
        
        # Get VTK components
        self.render_window = self.pipeline.render_window
        self.interactor = self.pipeline.interactor
        self.renderer = self.pipeline.renderer
```

### Usage 2: Add Volume to Renderer

```python
def render_volume(self, volume_data):
    """
    Render 3D volume using VTK pipeline.
    
    Args:
        volume_data: VTK image data or numpy array
    """
    # Set volume data
    self.pipeline.set_volume_data(volume_data)
    
    # Alternatively, if volume_data is numpy array:
    # self.pipeline.set_numpy_volume(volume_data, spacing=(1, 1, 1))
    
    # Render and start interaction
    self.render_window.Render()
    # self.interactor.Start()  # For standalone app
```

### Usage 3: Apply Transfer Functions for Color/Opacity

```python
def apply_bone_rendering(self):
    """
    Apply professional bone rendering (white/gray tones).
    Uses color and opacity transfer functions from reference.
    """
    # Set up color transfer function (appearance)
    color_tf = self.pipeline.set_color_transfer_function(
        points=[
            (0, (0, 0, 0)),        # Black at 0 HU
            (500, (0.5, 0.5, 0.5)), # Gray at 500 HU
            (3000, (1, 1, 1))       # White at 3000 HU
        ]
    )
    
    # Set up opacity transfer function (transparency)
    opacity_tf = self.pipeline.set_opacity_transfer_function(
        points=[
            (0, 0),         # Transparent below 0 HU
            (500, 0.5),     # Semi-transparent
            (3000, 1.0)     # Opaque at high HU
        ]
    )
    
    self.render_window.Render()
```

### Usage 4: Set Camera Presets

```python
def set_view(self, view_type):
    """
    Set standard orthogonal views.
    
    Args:
        view_type: "axial", "sagittal", "coronal", "oblique"
    """
    # Apply preset camera angle
    self.camera_manager.apply_preset(view_type)
    
    # Fit camera to volume
    self.camera_manager.fit_to_volume()
    
    self.render_window.Render()
    
    # Example usage:
    # self.set_view("axial")    # Top-down view
    # self.set_view("sagittal") # Side view
    # self.set_view("coronal")  # Front view
```

### Usage 5: Screenshot & Export

```python
def save_screenshot(self, filename):
    """
    Save current render as image.
    """
    success = self.pipeline.save_screenshot(filename)
    
    if success:
        print(f"Screenshot saved: {filename}")
    else:
        print("Screenshot save failed")
```

### Usage 6: Interactive Controls

```python
def setup_interactive_controls(self):
    """
    Setup keyboard shortcuts for viewer.
    Reference pipeline supports:
        'r' - Reset camera
        'f' - Fit to volume
        's' - Save screenshot
    """
    def on_key_press(obj, event):
        key = obj.GetKeyCode()
        
        if key == 'r':
            self.camera_manager.reset_camera()
            print("Camera reset")
            
        elif key == 'f':
            self.camera_manager.fit_to_volume()
            print("Fit to volume")
            
        elif key == 's':
            self.save_screenshot("screenshot.png")
            print("Screenshot saved")
    
    # Set up key press observer
    self.interactor.AddObserver("KeyPressEvent", on_key_press)
```

---

## 3️⃣ IMAGE FILTERS - `filters.py`

### Expected Workflow:
```
User selects filter
  → Apply filter to volume
    → Update rendering
      → Display filtered result
```

### Usage 1: Apply Individual Filters

```python
# In filters.py
from references.medical_filters.medical_image_filters import (
    SmoothingFilters,
    EdgeDetection,
    MorphologicalOps,
    IntensityOps,
    ThresholdingOps,
    FilterChain,
    MedicalFilterPresets
)
import numpy as np


class ImageProcessor:
    """Image processing using reference filters"""
    
    def __init__(self, volume_data):
        self.original_volume = volume_data
        self.processed_volume = volume_data.copy()
```

### Usage 2: Smooth Image

```python
def denoise_volume(self, sigma=0.8):
    """
    Smooth volume to reduce noise.
    Uses Gaussian smoothing from reference.
    """
    smoother = SmoothingFilters(self.processed_volume)
    
    # Apply Gaussian smooth
    self.processed_volume = smoother.gaussian_smooth(sigma=sigma)
    # sigma: 0.5 (light) to 2.0 (heavy)
    
    return self.processed_volume
```

### Usage 3: Edge Detection

```python
def enhance_edges(self):
    """
    Detect and enhance edges.
    Useful for anatomical structure visualization.
    """
    edge_detector = EdgeDetection(self.processed_volume)
    
    # Apply Sobel edge detection
    edges = edge_detector.sobel_edge_detection()
    
    self.processed_volume = edges
    return edges
```

### Usage 4: Morphological Operations

```python
def clean_segmentation(self):
    """
    Remove small artifacts from segmentation.
    Uses morphological opening (erosion then dilation).
    """
    morph = MorphologicalOps(self.processed_volume)
    
    # Remove small noise
    cleaned = morph.open_operation(kernel_size=3)
    
    self.processed_volume = cleaned
    return cleaned
```

### Usage 5: Thresholding

```python
def threshold_volume(self, threshold_value=100):
    """
    Convert to binary using threshold.
    Useful for segmentation.
    """
    threshold = ThresholdingOps(self.processed_volume)
    
    # Simple threshold
    binary = threshold.simple_threshold(threshold_value)
    
    # Or use Otsu's automatic threshold
    # binary = threshold.otsu_threshold()
    
    self.processed_volume = binary
    return binary
```

### Usage 6: Filter Chains - Complex Pipelines

```python
def denoise_and_segment(self, blur_sigma=0.8, threshold_val=100):
    """
    Complex pipeline: Denoise → Threshold → Clean
    Uses FilterChain for readable chaining.
    """
    # Create filter chain
    chain = FilterChain(self.original_volume.copy())
    
    # Chain filters together (fluent interface)
    result = (chain
        .add_gaussian_smooth(blur_sigma)
        .add_threshold(threshold_val)
        .add_open_morph(kernel_size=3)
        .get_result()
    )
    
    self.processed_volume = result
    return result
```

### Usage 7: Use Presets for Common Tasks

```python
def apply_lung_segmentation(self):
    """
    Apply professional lung segmentation preset.
    Denoise CT → Edge enhance → Segment lungs.
    """
    presets = MedicalFilterPresets(self.original_volume)
    
    # Apply lung segmentation preset
    segmented = presets.segment_lung()
    
    self.processed_volume = segmented
    return segmented


def denoise_ct(self):
    """Apply standard CT denoising preset."""
    presets = MedicalFilterPresets(self.original_volume)
    denoised = presets.denoise_ct()
    self.processed_volume = denoised
    return denoised
```

---

## 4️⃣ TRANSFER FUNCTIONS - `view_presets.py`

### Expected Workflow:
```
User clicks "Bone Preset"
  → Load transfer function JSON
    → Create VTK transfer functions
      → Apply to volume actor
        → Render with preset colors
```

### Usage 1: Load and Apply Transfer Function Presets

```python
# In view_presets.py
from references.vtk_transfer_functions.transfer_function_loader import (
    TransferFunctionLoader
)


class PresetManager:
    """Manage rendering presets using reference loader"""
    
    def __init__(self, volume_actor):
        self.volume_actor = volume_actor
        self.tf_loader = TransferFunctionLoader()
```

### Usage 2: Apply Bone Preset

```python
def apply_bone_preset(self):
    """
    Load and apply bone rendering preset.
    White/gray appearance for skeletal structures.
    """
    # Load preset from JSON file
    bone_config = self.tf_loader.load_json_config(
        "references/vtk_transfer_functions/bone_tf.json"
    )
    
    # Create VTK transfer functions from config
    color_tf = self.tf_loader.create_color_transfer(bone_config)
    opacity_tf = self.tf_loader.create_opacity_transfer(bone_config)
    
    # Apply to volume property
    volume_property = self.volume_actor.GetProperty()
    volume_property.SetColor(color_tf)
    volume_property.SetScalarOpacity(opacity_tf)
    
    return volume_property
```

### Usage 3: Apply Soft Tissue Preset

```python
def apply_soft_tissue_preset(self):
    """
    Load and apply soft tissue rendering preset.
    Red/pink appearance for organs.
    """
    # Load preset from JSON
    soft_config = self.tf_loader.load_json_config(
        "references/vtk_transfer_functions/soft_tf.json"
    )
    
    # Create and apply transfer functions
    color_tf = self.tf_loader.create_color_transfer(soft_config)
    opacity_tf = self.tf_loader.create_opacity_transfer(soft_config)
    
    volume_property = self.volume_actor.GetProperty()
    volume_property.SetColor(color_tf)
    volume_property.SetScalarOpacity(opacity_tf)
    
    return volume_property
```

### Usage 4: Create Custom Presets

```python
def create_custom_preset(self, name, color_points, opacity_points):
    """
    Create custom transfer function preset.
    
    Args:
        color_points: [(value, (r, g, b)), ...]
        opacity_points: [(value, opacity), ...]
    """
    config = {
        'name': name,
        'color_points': color_points,
        'opacity_points': opacity_points
    }
    
    color_tf = self.tf_loader.create_color_transfer(config)
    opacity_tf = self.tf_loader.create_opacity_transfer(config)
    
    volume_property = self.volume_actor.GetProperty()
    volume_property.SetColor(color_tf)
    volume_property.SetScalarOpacity(opacity_tf)
    
    return volume_property
```

---

## 5️⃣ SLICE PLANES - `slice_nodes.py`

### Expected Workflow:
```
User activates "Slice View"
  → Create orthogonal slices (axial, sagittal, coronal)
    → Display as 2D images
      → Allow dragging to move slices
        → Update slice planes as user drags
```

### Usage 1: Create Orthogonal Slices

```python
# In slice_nodes.py
from references.vtk_slice_plane_interaction.vtk_slice_plane_interaction import (
    BasicSlicePlane,
    InteractiveSlicePlane,
    MultiSlicePlanes,
    SliceNode
)


class SliceManager:
    """Manage slice planes using reference classes"""
    
    def __init__(self, volume_data, renderer):
        self.volume_data = volume_data
        self.renderer = renderer
        self.multi_slices = MultiSlicePlanes(volume_data, renderer)
```

### Usage 2: Show Multi-Plane View (Axial, Sagittal, Coronal)

```python
def show_orthogonal_slices(self, position=None):
    """
    Show standard orthogonal slices.
    Typical medical imaging multi-plane view.
    """
    if position is None:
        # Default to center of volume
        position = self.multi_slices.get_volume_center()
    
    # Create slices at position
    self.multi_slices.create_slice_at_position(
        position,
        orientations=['axial', 'sagittal', 'coronal']
    )
    
    # Add to renderer for display
    self.multi_slices.add_to_renderer()
    
    self.renderer.Render()
```

### Usage 3: Interactive Slice Movement

```python
def enable_interactive_slices(self):
    """
    Enable user to drag slices to new positions.
    """
    # Convert basic slices to interactive
    for orientation in ['axial', 'sagittal', 'coronal']:
        basic_slice = self.multi_slices.get_slice(orientation)
        
        # Create interactive version
        interactive = InteractiveSlicePlane(
            basic_slice.plane,
            self.renderer
        )
        
        # Set drag callback
        interactive.on_drag = self._on_slice_drag
        
        # Update reference
        self.multi_slices.set_slice(orientation, interactive)
    
    self.renderer.Render()


def _on_slice_drag(self, position):
    """Callback when user drags a slice"""
    print(f"Slice moved to: {position}")
    self.renderer.Render()
```

### Usage 4: Slice Bookmarking

```python
def save_slice_node(self, name):
    """
    Save current slice configuration as bookmark.
    Can be restored later.
    """
    # Get current slice node state
    slice_node = SliceNode()
    
    # Capture current positions
    for orientation in ['axial', 'sagittal', 'coronal']:
        slice_plane = self.multi_slices.get_slice(orientation)
        slice_node.set_position(orientation, slice_plane.position)
    
    # Save with name
    slice_node.save_to_file(f"slice_bookmarks/{name}.json")
    
    print(f"Slice node saved: {name}")


def restore_slice_node(self, name):
    """
    Restore saved slice configuration.
    """
    # Load from file
    slice_node = SliceNode.load_from_file(f"slice_bookmarks/{name}.json")
    
    # Apply positions
    for orientation, position in slice_node.positions.items():
        slice_plane = self.multi_slices.get_slice(orientation)
        slice_plane.set_position(position)
    
    self.renderer.Render()
    print(f"Slice node restored: {name}")
```

---

## 6️⃣ CLIPPING PLANES - `clipping.py`

### Expected Workflow:
```
User clicks "Add Clipping Plane"
  → Create plane in 3D view
    → User drags to position
      → Volume clips to plane
        → Show only portion above/below plane
```

### Usage 1: Basic Plane Clipping

```python
# In clipping.py
from references.pyvista_clip_plane.pyvista_clip_plane_example import (
    InteractiveClipper
)


class ClippingManager:
    """Manage clipping planes using reference implementation"""
    
    def __init__(self, volume_mesh):
        self.volume_mesh = volume_mesh
        self.clippers = []
```

### Usage 2: Add Interactive Clipping Plane

```python
def add_clipping_plane(self):
    """
    Add interactive clipping plane to scene.
    User can drag plane to adjust clipping region.
    """
    # Create interactive clipper
    clipper = InteractiveClipper(
        mesh=self.volume_mesh,
        origin=(0, 0, 0),
        normal=(1, 0, 0)  # Normal vector (X direction)
    )
    
    # Set up for user interaction
    clipper.enable_interaction()
    
    self.clippers.append(clipper)
    
    return clipper
```

### Usage 3: Multiple Clipping Planes

```python
def add_box_clipping(self):
    """
    Add box clipping (intersection of 6 planes).
    Clips volume to box region.
    """
    clippers = []
    
    # Create 6 clipping planes for box bounds
    for axis in [0, 1, 2]:  # X, Y, Z
        for direction in [1, -1]:  # Positive, negative
            normal = [0, 0, 0]
            normal[axis] = direction
            
            clipper = InteractiveClipper(
                mesh=self.volume_mesh,
                origin=(0, 0, 0),
                normal=tuple(normal)
            )
            clippers.append(clipper)
    
    self.clippers.extend(clippers)
    return clippers
```

### Usage 4: Get Clipped Result

```python
def get_clipped_volume(self):
    """
    Get volume after all clipping planes applied.
    """
    result = self.volume_mesh.copy()
    
    # Apply each clipping plane
    for clipper in self.clippers:
        result = clipper.apply_clip(result)
    
    return result
```

---

## 7️⃣ UI LAYOUT - `ui_layout.py`

### Expected Workflow:
```
Application starts
  → Load dark theme
    → Create sidebar with tool panels
      → Use Spec Kit components
        → Display professional UI
```

### Usage 1: Apply Dark Theme

```python
# In ui_layout.py
from spec_kit_integration import SpecKitTheme
from references.ui_samples.dark_theme import dark_theme_stylesheet


class UILayout:
    """Application UI layout with professional theming"""
    
    def __init__(self, main_window):
        self.main_window = main_window
        self._setup_theme()
```

### Usage 2: Setup Dark Theme

```python
def _setup_theme(self):
    """
    Apply Spec Kit dark theme to application.
    """
    # Get complete stylesheet
    stylesheet = SpecKitTheme.get_stylesheet()
    
    # Apply to main window
    self.main_window.setStyleSheet(stylesheet)
    
    # Alternative: Use reference stylesheet
    # self.main_window.setStyleSheet(dark_theme_stylesheet)
```

### Usage 3: Create Spec Kit Sidebar

```python
def create_sidebar(self):
    """
    Create professional sidebar with Spec Kit components.
    """
    from spec_kit_integration import SpecKitButton, SpecKitCard
    from PySide6.QtWidgets import QVBoxLayout
    
    sidebar_layout = QVBoxLayout()
    
    # File Operations Card
    file_card = SpecKitCard("File Operations")
    load_btn = SpecKitButton("📂 Load Volume")
    save_btn = SpecKitButton("💾 Save Volume")
    file_card.add_widget(load_btn)
    file_card.add_widget(save_btn)
    sidebar_layout.addWidget(file_card)
    
    # View Presets Card
    presets_card = SpecKitCard("View Presets")
    bone_btn = SpecKitButton("🦴 Bone")
    soft_btn = SpecKitButton("🫀 Soft Tissue")
    presets_card.add_widget(bone_btn)
    presets_card.add_widget(soft_btn)
    sidebar_layout.addWidget(presets_card)
    
    # Tools Card
    tools_card = SpecKitCard("Tools")
    slice_btn = SpecKitButton("✂️ Slice Planes")
    clip_btn = SpecKitButton("🔪 Clipping")
    tools_card.add_widget(slice_btn)
    tools_card.add_widget(clip_btn)
    sidebar_layout.addWidget(tools_card)
    
    # Filters Card
    filters_card = SpecKitCard("Filters")
    denoise_btn = SpecKitButton("🧼 Denoise")
    edge_btn = SpecKitButton("🔍 Edge Detect")
    filters_card.add_widget(denoise_btn)
    filters_card.add_widget(edge_btn)
    sidebar_layout.addWidget(filters_card)
    
    sidebar_layout.addStretch()
    
    return sidebar_layout
```

### Usage 4: Use Spec Kit Color System

```python
def apply_status_indicator(self, status):
    """
    Show status with color-coded indicator.
    Uses Spec Kit color palette.
    """
    from spec_kit_integration import SpecKitTheme
    from PySide6.QtWidgets import QLabel
    
    status_label = QLabel(f"Status: {status}")
    
    if status == "Loading":
        color = SpecKitTheme.get_color("warning")  # Orange
    elif status == "Ready":
        color = SpecKitTheme.get_color("success")  # Green
    elif status == "Error":
        color = SpecKitTheme.get_color("error")    # Red
    else:
        color = SpecKitTheme.get_color("text")     # Default
    
    status_label.setStyleSheet(f"color: {color}; font-weight: bold;")
    
    return status_label
```

---

## 📚 ARCHITECTURE GUIDES USAGE

### Slicer Guides for Understanding Patterns

**When to use:**
- **slicer_transfer_functions.md** - Understanding color mapping concepts
  - How Window/Level works in DICOM
  - Designing custom transfer functions
  - Color ramp theory

- **slicer_segment_display_nodes.md** - Understanding segmentation overlays
  - How to display segmentation masks
  - Label map concepts
  - 2D/3D rendering coordination

- **slicer_mrml_slice_node.md** - Understanding slice plane persistence
  - SliceToRAS matrix concept
  - RAS coordinate system
  - Saving/restoring slice states

### Example: Use Slicer Guide to Implement Custom Feature

```python
# Reading slicer_transfer_functions.md to understand concept
# Then implementing custom transfer function:

def create_lung_preset(self):
    """
    Create custom lung visualization.
    Concepts learned from slicer_transfer_functions.md:
    - Window/Level for DICOM
    - Color ramp design
    - Opacity mapping
    """
    from references.vtk_transfer_functions.transfer_function_loader import (
        TransferFunctionLoader
    )
    
    loader = TransferFunctionLoader()
    
    # CT Hounsfield Units mapping
    # Air: -1000, Lung: -500, Fat: -100, Water: 0, Bone: +1000+
    config = {
        'color_points': [
            (-1000, (0, 0, 0)),      # Black for air
            (-500, (0.3, 0.3, 0.3)), # Dark gray for lung
            (100, (1, 1, 1))         # White for bone
        ],
        'opacity_points': [
            (-1000, 0),      # Transparent air
            (-500, 0.3),     # Semi-transparent lung
            (100, 1.0)       # Opaque bone
        ]
    }
    
    color_tf = loader.create_color_transfer(config)
    opacity_tf = loader.create_opacity_transfer(config)
    
    return color_tf, opacity_tf
```

---

## 🔄 COMPLETE INTEGRATION FLOW

Here's how all references work together in a complete workflow:

```
1. USER LOADS DICOM FILE
   ↓
   loader.py uses → dicom_file_loader.py
   Extract volume & metadata
   ↓
   
2. VOLUME DISPLAYED IN 3D
   ↓
   viewer_core.py uses → vtk_rendering_pipeline.py
   Create VTK rendering
   ↓
   
3. USER SELECTS "BONE" PRESET
   ↓
   view_presets.py uses → transfer_function_loader.py
   Load bone_tf.json → Apply colors
   ↓
   
4. USER ENABLES SLICE PLANES
   ↓
   slice_nodes.py uses → vtk_slice_plane_interaction.py
   Create orthogonal slices
   ↓
   
5. USER APPLIES DENOISE FILTER
   ↓
   filters.py uses → medical_image_filters.py
   Apply Gaussian smooth → Update rendering
   ↓
   
6. USER ADDS CLIPPING PLANE
   ↓
   clipping.py uses → pyvista_clip_plane_example.py
   Add interactive plane → Show clipped volume
   ↓
   
7. USER CHANGES VIEW TO SAGITTAL
   ↓
   viewer_core.py uses → vtk_rendering_pipeline.py (camera)
   Apply sagittal preset → Rotate view
   ↓
   
8. USER TAKES SCREENSHOT
   ↓
   viewer_core.py uses → vtk_rendering_pipeline.py
   Save current render → Export PNG
```

---

## ✅ IMPLEMENTATION CHECKLIST

- [ ] Import all reference modules at top of each file
- [ ] Initialize reference classes in `__init__` methods
- [ ] Use reference classes for data processing
- [ ] Handle errors gracefully with try/except
- [ ] Test each integration point independently
- [ ] Verify visual output matches expected result
- [ ] Add user feedback (progress bars, status messages)
- [ ] Optimize performance for large datasets
- [ ] Document any customizations to reference code
- [ ] Create unit tests for each integration

---

## 🚀 RECOMMENDED IMPLEMENTATION ORDER

1. **Week 1-2: File I/O**
   - Implement DICOM/NIfTI loading
   - Test with real medical data
   - Verify metadata extraction

2. **Week 2-3: VTK Rendering**
   - Setup rendering pipeline
   - Connect to loader
   - Test interactive controls

3. **Week 3: Transfer Functions**
   - Load presets from JSON
   - Apply to volume
   - Test color mapping

4. **Week 4: Slice Planes**
   - Create orthogonal slices
   - Enable interaction
   - Save/restore bookmarks

5. **Week 4-5: Filters & Clipping**
   - Implement filters
   - Add clipping planes
   - Test performance

6. **Week 5: UI Polish**
   - Apply Spec Kit theme
   - Create sidebar
   - Add user feedback

---

## 📖 REFERENCE DOCUMENTATION

For detailed API reference:
- `COMPLETE_REFERENCE_CATALOG.txt` - All reference files detailed
- `DELIVERY_SUMMARY.txt` - Implementation roadmap
- `FILE_INDEX.txt` - Visual file guide
- Individual reference files - Inline documentation

---

**Status:** ✅ Complete Usage Guide Ready

All reference code includes **inline documentation and examples**. Use this guide + reference file documentation for successful integration!

