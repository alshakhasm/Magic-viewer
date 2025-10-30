# 🚀 QUICK START - Copy & Paste Implementation Examples

This file contains ready-to-use code snippets you can copy directly into your modules.

---

## 1. LOADER.PY - Load DICOM Files

```python
# Copy this into loader.py

from references.file_io_loaders.format_detection_router import (
    FileFormatDetector,
    MedicalImageLoader,
)
from references.file_io_loaders.dicom_file_loader import DICOMSeriesHandler


class VolumeLoader:
    def __init__(self):
        self.detector = FileFormatDetector()
        self.loader = MedicalImageLoader()
        self.volume = None

    def load_file(self, file_path):
        """Load any medical format automatically"""
        try:
            # Auto-detect format
            file_format = self.detector.detect_format(file_path)
            print(f"Loading {file_format}: {file_path}")
            
            # Load with unified interface
            self.volume = self.loader.load(file_path)
            print("✅ File loaded successfully")
            return self.volume
            
        except Exception as e:
            print(f"❌ Load failed: {e}")
            return None

    def load_dicom_series(self, directory):
        """Load DICOM series with proper ordering"""
        handler = DICOMSeriesHandler(directory)
        series_list = handler.find_series()
        
        if not series_list:
            print("❌ No DICOM series found")
            return None
        
        series_id = series_list[0]
        handler.sort_by_slice_location(series_id)
        self.volume = handler.load_volume_as_numpy(series_id)
        
        info = handler.get_series_info(series_id)
        print(f"✅ Loaded: {info['PatientName']} - {info['Modality']}")
        
        return self.volume
```

---

## 2. VIEWER_CORE.PY - VTK Rendering

```python
# Copy this into viewer_core.py

from references.vtk_rendering.vtk_rendering_pipeline import (
    VTKVolumRenderingPipeline,
    CameraManager,
)


class VTKViewer:
    def __init__(self):
        self.pipeline = VTKVolumRenderingPipeline()
        self.camera = CameraManager(self.pipeline.renderer)

    def render_volume(self, volume_data):
        """Display 3D volume"""
        self.pipeline.set_volume_data(volume_data)
        self.pipeline.render_window.Render()
        print("✅ Volume rendered")

    def set_view(self, view_type):
        """Change camera view"""
        self.camera.apply_preset(view_type)  # "axial", "sagittal", "coronal"
        self.pipeline.render_window.Render()
        print(f"✅ View changed to {view_type}")

    def screenshot(self, filename):
        """Save screenshot"""
        self.pipeline.save_screenshot(filename)
        print(f"✅ Screenshot saved: {filename}")

    def get_window(self):
        """Get render window for embedding in UI"""
        return self.pipeline.render_window
```

---

## 3. FILTERS.PY - Image Processing

```python
# Copy this into filters.py

from references.medical_filters.medical_image_filters import (
    SmoothingFilters,
    FilterChain,
    MedicalFilterPresets,
)


class ImageFilters:
    def __init__(self, volume):
        self.volume = volume

    def denoise(self, strength=0.8):
        """Smooth to reduce noise"""
        smoother = SmoothingFilters(self.volume)
        result = smoother.gaussian_smooth(sigma=strength)
        print(f"✅ Denoised (σ={strength})")
        return result

    def complex_pipeline(self):
        """Chain multiple filters"""
        result = (FilterChain(self.volume)
            .add_gaussian_smooth(0.8)
            .add_threshold(100)
            .add_open_morph(kernel_size=3)
            .get_result()
        )
        print("✅ Complex pipeline applied")
        return result

    def lung_segment(self):
        """Segment lungs (CT preset)"""
        presets = MedicalFilterPresets(self.volume)
        result = presets.segment_lung()
        print("✅ Lung segmentation applied")
        return result
```

---

## 4. VIEW_PRESETS.PY - Transfer Functions

```python
# Copy this into view_presets.py

from references.vtk_transfer_functions.transfer_function_loader import (
    TransferFunctionLoader
)


class PresetManager:
    def __init__(self, volume_actor):
        self.actor = volume_actor
        self.loader = TransferFunctionLoader()

    def apply_bone(self):
        """Apply bone rendering"""
        config = self.loader.load_json_config(
            "magic_viewer/references/vtk_transfer_functions/bone_tf.json"
        )
        color_tf = self.loader.create_color_transfer(config)
        opacity_tf = self.loader.create_opacity_transfer(config)
        
        vol_prop = self.actor.GetProperty()
        vol_prop.SetColor(color_tf)
        vol_prop.SetScalarOpacity(opacity_tf)
        print("✅ Bone preset applied")

    def apply_soft_tissue(self):
        """Apply soft tissue rendering"""
        config = self.loader.load_json_config(
            "magic_viewer/references/vtk_transfer_functions/soft_tf.json"
        )
        color_tf = self.loader.create_color_transfer(config)
        opacity_tf = self.loader.create_opacity_transfer(config)
        
        vol_prop = self.actor.GetProperty()
        vol_prop.SetColor(color_tf)
        vol_prop.SetScalarOpacity(opacity_tf)
        print("✅ Soft tissue preset applied")
```

---

## 5. SLICE_NODES.PY - Slice Planes

```python
# Copy this into slice_nodes.py

from references.vtk_slice_plane_interaction.vtk_slice_plane_interaction import (
    MultiSlicePlanes,
    SliceNode,
)


class SlicePlaneManager:
    def __init__(self, volume, renderer):
        self.volume = volume
        self.renderer = renderer
        self.slices = MultiSlicePlanes(volume, renderer)

    def create_slices(self):
        """Create axial, sagittal, coronal slices"""
        self.slices.create_slice_at_position(
            self.slices.get_volume_center(),
            orientations=['axial', 'sagittal', 'coronal']
        )
        self.slices.add_to_renderer()
        self.renderer.Render()
        print("✅ Slices created")

    def save_bookmark(self, name):
        """Save current slice position"""
        node = SliceNode()
        for orient in ['axial', 'sagittal', 'coronal']:
            plane = self.slices.get_slice(orient)
            node.set_position(orient, plane.position)
        node.save_to_file(f"slice_bookmarks/{name}.json")
        print(f"✅ Saved bookmark: {name}")

    def restore_bookmark(self, name):
        """Restore saved slice position"""
        node = SliceNode.load_from_file(f"slice_bookmarks/{name}.json")
        for orient, pos in node.positions.items():
            self.slices.get_slice(orient).set_position(pos)
        self.renderer.Render()
        print(f"✅ Restored bookmark: {name}")
```

---

## 6. CLIPPING.PY - Clipping Planes

```python
# Copy this into clipping.py

from references.pyvista_clip_plane.pyvista_clip_plane_example import (
    InteractiveClipper
)


class ClipManager:
    def __init__(self, volume_mesh):
        self.mesh = volume_mesh
        self.clippers = []

    def add_plane(self):
        """Add interactive clipping plane"""
        clipper = InteractiveClipper(
            mesh=self.mesh,
            origin=(0, 0, 0),
            normal=(1, 0, 0)
        )
        clipper.enable_interaction()
        self.clippers.append(clipper)
        print("✅ Clipping plane added")
        return clipper

    def add_box(self):
        """Add box clipping (6 planes)"""
        for axis in range(3):
            for direction in [1, -1]:
                normal = [0, 0, 0]
                normal[axis] = direction
                clipper = InteractiveClipper(
                    self.mesh,
                    (0, 0, 0),
                    tuple(normal)
                )
                self.clippers.append(clipper)
        print("✅ Box clipping added")

    def get_clipped(self):
        """Get result after all clipping"""
        result = self.mesh.copy()
        for clipper in self.clippers:
            result = clipper.apply_clip(result)
        return result
```

---

## 7. UI_LAYOUT.PY - Dark Theme & Spec Kit

```python
# Copy this into ui_layout.py

from spec_kit_integration import SpecKitTheme, SpecKitButton, SpecKitCard
from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QWidget


class AppLayout(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """Create UI with Spec Kit theme"""
        # Apply theme
        self.setStyleSheet(SpecKitTheme.get_stylesheet())
        
        # Create main widget
        main_widget = QWidget()
        layout = QVBoxLayout()
        
        # File Operations Card
        file_card = SpecKitCard("📂 File Operations")
        load_btn = SpecKitButton("Load Volume")
        save_btn = SpecKitButton("Save Volume")
        file_card.add_widget(load_btn)
        file_card.add_widget(save_btn)
        layout.addWidget(file_card)
        
        # View Presets Card
        preset_card = SpecKitCard("🎨 View Presets")
        bone_btn = SpecKitButton("Bone")
        soft_btn = SpecKitButton("Soft Tissue")
        preset_card.add_widget(bone_btn)
        preset_card.add_widget(soft_btn)
        layout.addWidget(preset_card)
        
        # Tools Card
        tools_card = SpecKitCard("🔧 Tools")
        slice_btn = SpecKitButton("Slice Planes")
        clip_btn = SpecKitButton("Clipping")
        tools_card.add_widget(slice_btn)
        tools_card.add_widget(clip_btn)
        layout.addWidget(tools_card)
        
        # Filters Card
        filter_card = SpecKitCard("🧬 Filters")
        denoise_btn = SpecKitButton("Denoise")
        edge_btn = SpecKitButton("Edge Detect")
        filter_card.add_widget(denoise_btn)
        filter_card.add_widget(edge_btn)
        layout.addWidget(filter_card)
        
        layout.addStretch()
        main_widget.setLayout(layout)
        self.setCentralWidget(main_widget)
        self.setWindowTitle("Magic Viewer")
        self.resize(400, 600)
```

---

## 8. MAIN.PY - Complete Application Flow

```python
# Copy this into main.py

import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QHBoxLayout, QWidget
from loader import VolumeLoader
from viewer_core import VTKViewer
from ui_layout import AppLayout
from filters import ImageFilters
from view_presets import PresetManager


class MagicViewerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_components()
        self.setup_ui()

    def init_components(self):
        """Initialize all reference components"""
        self.loader = VolumeLoader()
        self.viewer = VTKViewer()
        self.filters = None
        self.presets = None

    def setup_ui(self):
        """Create application UI"""
        main_widget = QWidget()
        layout = QHBoxLayout()
        
        # Add VTK widget to left side
        self.vtk_window = self.viewer.get_window()
        layout.addWidget(self.vtk_window)
        
        # Add sidebar to right side
        self.sidebar = AppLayout()
        layout.addWidget(self.sidebar)
        
        main_widget.setLayout(layout)
        self.setCentralWidget(main_widget)
        self.setWindowTitle("Magic Viewer")
        self.resize(1200, 800)

    def load_volume(self, filepath):
        """Load and display volume"""
        print(f"Loading {filepath}...")
        volume = self.loader.load_file(filepath)
        
        if volume is not None:
            self.viewer.render_volume(volume)
            self.filters = ImageFilters(volume)
            self.presets = PresetManager(self.viewer.pipeline.volume)
            print("✅ Ready to view and edit!")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MagicViewerApp()
    window.show()
    sys.exit(app.exec())
```

---

## 🔗 INTEGRATION EXAMPLE - Connected Workflow

```python
# Example: Complete workflow connecting all components

def complete_medical_imaging_workflow():
    """Full example: Load → Render → Filter → Save"""
    
    # 1. Load DICOM
    loader = VolumeLoader()
    volume = loader.load_dicom_series("/path/to/dicom/folder")
    
    # 2. Display in 3D
    viewer = VTKViewer()
    viewer.render_volume(volume)
    
    # 3. Apply bone preset
    presets = PresetManager(viewer.pipeline.volume)
    presets.apply_bone()
    
    # 4. Create slices
    slices = SlicePlaneManager(volume, viewer.pipeline.renderer)
    slices.create_slices()
    slices.save_bookmark("initial_view")
    
    # 5. Apply denoising
    filters = ImageFilters(volume)
    denoised = filters.denoise(strength=1.0)
    viewer.render_volume(denoised)
    
    # 6. Add clipping plane
    clipping = ClipManager(volume)
    clipping.add_plane()
    
    # 7. Save view
    viewer.screenshot("medical_view.png")
    print("✅ Complete workflow finished!")
```

---

## 📋 IMPLEMENTATION CHECKLIST

Use this when implementing each module:

### For loader.py:
- [ ] Copy VolumeLoader class
- [ ] Import reference modules
- [ ] Test with DICOM file
- [ ] Test with NIfTI file
- [ ] Test with mixed formats

### For viewer_core.py:
- [ ] Copy VTKViewer class
- [ ] Connect to loader
- [ ] Test rendering
- [ ] Test camera controls
- [ ] Test screenshot

### For filters.py:
- [ ] Copy ImageFilters class
- [ ] Implement denoise
- [ ] Implement pipeline
- [ ] Implement presets
- [ ] Test performance

### For view_presets.py:
- [ ] Copy PresetManager class
- [ ] Load bone preset
- [ ] Load soft tissue preset
- [ ] Test color mapping
- [ ] Test opacity

### For slice_nodes.py:
- [ ] Copy SlicePlaneManager class
- [ ] Create slices
- [ ] Enable interaction
- [ ] Save bookmarks
- [ ] Test restore

### For clipping.py:
- [ ] Copy ClipManager class
- [ ] Add plane clipping
- [ ] Add box clipping
- [ ] Enable interaction
- [ ] Test performance

### For ui_layout.py:
- [ ] Copy AppLayout class
- [ ] Apply Spec Kit theme
- [ ] Create all cards
- [ ] Add buttons
- [ ] Connect signals

### For main.py:
- [ ] Copy MagicViewerApp class
- [ ] Initialize all components
- [ ] Create main layout
- [ ] Add file dialog
- [ ] Connect signals

---

## 🎯 TESTING EACH COMPONENT

```python
# Test loader
from loader import VolumeLoader
loader = VolumeLoader()
vol = loader.load_file("test.dcm")
print("✅ Loader working" if vol is not None else "❌ Loader failed")

# Test viewer
from viewer_core import VTKViewer
viewer = VTKViewer()
viewer.render_volume(vol)
print("✅ Viewer working")

# Test filters
from filters import ImageFilters
filters = ImageFilters(vol)
result = filters.denoise()
print("✅ Filters working")

# Test presets
from view_presets import PresetManager
presets = PresetManager(viewer.pipeline.volume)
presets.apply_bone()
print("✅ Presets working")
```

---

## ⚠️ COMMON ISSUES & SOLUTIONS

**Issue:** "ImportError: No module named 'references'"
**Solution:** Make sure files are in `magic_viewer/references/` directory

**Issue:** "VTK ImportError"
**Solution:** Activate virtual environment: `source .venv/bin/activate`

**Issue:** "Volume appears black"
**Solution:** Apply transfer function preset (bone, soft tissue, etc.)

**Issue:** "Rendering too slow"
**Solution:** Reduce volume resolution or use faster rendering mode

---

**Status:** ✅ Ready to Copy & Paste

Start with loader.py, then viewer_core.py, then add features one by one!

