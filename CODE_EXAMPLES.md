# Magic Viewer - Code Examples

Complete working code examples for common tasks.

---

## 🔧 Example 1: Basic Viewer Application

**File:** `example_basic_viewer.py`

```python
#!/usr/bin/env python3
"""
Basic Magic Viewer Application
Loads a volume and displays it
"""

from PySide6.QtWidgets import QApplication
from magic_viewer.ui_layout import MagicViewerUI
import sys

def main():
    """Launch basic viewer"""
    app = QApplication(sys.argv)
    
    # Create and show main UI
    viewer = MagicViewerUI()
    viewer.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
```

**Run:** `python example_basic_viewer.py`

---

## 🎯 Example 2: Load File with Preset

**File:** `example_load_volume.py`

```python
#!/usr/bin/env python3
"""
Load volume and apply preset
"""

from magic_viewer.loader import FileLoader
from magic_viewer.view_presets import ViewPresets
from magic_viewer.viewer_core import ViewerCore

def main():
    """Load and display volume"""
    
    # File path
    volume_file = "patient_volume.nrrd"
    
    # Load volume
    print(f"Loading {volume_file}...")
    volume_data = FileLoader.load_volume(volume_file)
    
    if volume_data is None:
        print("Error loading file!")
        return
    
    print(f"✓ Volume loaded: {volume_data.shape}")
    
    # Get preset
    preset = ViewPresets.BONE
    print(f"Applying preset: {preset['name']}")
    print(f"  Window Level: {preset['window_level']}")
    print(f"  Window Width: {preset['window_width']}")
    print(f"  Opacity: {preset['opacity']}")
    
    # Create viewer
    viewer = ViewerCore()
    viewer.load_volume(volume_file)
    
    # Render
    print("Rendering...")
    viewer.render()

if __name__ == "__main__":
    main()
```

**Run:** `python example_load_volume.py`

---

## 💾 Example 3: Save and Load Session

**File:** `example_session.py`

```python
#!/usr/bin/env python3
"""
Save and load project sessions
"""

from magic_viewer.session_state import SessionState
from magic_viewer.slice_nodes import SliceNode
import json

def save_session_example():
    """Create and save a session"""
    
    print("Creating session...")
    
    # Create session
    session = SessionState()
    session.session_name = "Cardiac CT - Patient 001"
    session.volume_path = "/data/cardiac_scan.nrrd"
    
    # Add segmentations
    session.add_segmentation("/data/left_ventricle.stl")
    session.add_segmentation("/data/right_ventricle.stl")
    
    # Set preset
    session.active_preset = "Soft Tissue"
    
    # Add slice bookmarks
    axial = SliceNode("Axial View", "axial", (0, 0, 0))
    coronal = SliceNode("Coronal View", "coronal", (0, 50, 0))
    
    session.add_slice_node(axial)
    session.add_slice_node(coronal)
    
    # Save
    filepath = "cardiac_session.magic_session.json"
    session.save_session(filepath)
    
    print(f"✓ Session saved: {filepath}")
    return filepath

def load_session_example(filepath):
    """Load a saved session"""
    
    print(f"Loading session from {filepath}...")
    
    # Load session
    session = SessionState.load_session(filepath)
    
    if session is None:
        print("Error loading session!")
        return
    
    # Display session info
    print(f"\n✓ Session loaded!")
    print(f"  Name: {session.session_name}")
    print(f"  Volume: {session.volume_path}")
    print(f"  Preset: {session.active_preset}")
    print(f"  Segmentations: {len(session.segmentations)}")
    print(f"  Slice Nodes: {len(session.slice_nodes)}")
    
    # Show segmentations
    for seg in session.segmentations:
        print(f"    - {seg}")
    
    # Show slice nodes
    for node_data in session.slice_nodes:
        print(f"    - {node_data['label']} ({node_data['orientation']})")

def main():
    """Run examples"""
    
    # Save session
    filepath = save_session_example()
    
    print("\n" + "="*50 + "\n")
    
    # Load session
    load_session_example(filepath)

if __name__ == "__main__":
    main()
```

**Run:** `python example_session.py`

---

## 🎨 Example 4: Create Custom UI

**File:** `example_custom_ui.py`

```python
#!/usr/bin/env python3
"""
Create custom UI with Spec Kit components
"""

from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout
from PySide6.QtCore import Qt
from magic_viewer.spec_kit_integration import (
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard,
    SpecKitTheme
)
import sys

class CustomViewerUI(QMainWindow):
    """Custom viewer UI using Spec Kit components"""
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup user interface"""
        
        self.setWindowTitle("Custom Viewer")
        self.setGeometry(100, 100, 600, 700)
        
        # Create central widget
        central = QWidget()
        self.setCentralWidget(central)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = SpecKitLabel("Medical Volume Viewer", style="display")
        layout.addWidget(title)
        
        # File Operations Card
        file_card = SpecKitCard("File Operations")
        
        load_btn = SpecKitButton("📁 Load Volume")
        load_btn.clicked.connect(self.on_load_clicked)
        file_card.add_widget(load_btn)
        
        load_seg_btn = SpecKitButton("📦 Load Segmentation")
        load_seg_btn.clicked.connect(self.on_load_seg_clicked)
        file_card.add_widget(load_seg_btn)
        
        layout.addWidget(file_card)
        
        # Presets Card
        preset_card = SpecKitCard("View Presets")
        
        bone_btn = SpecKitButton("🦴 Bone")
        bone_btn.clicked.connect(lambda: self.on_preset("Bone"))
        preset_card.add_widget(bone_btn)
        
        soft_btn = SpecKitButton("🫀 Soft Tissue")
        soft_btn.clicked.connect(lambda: self.on_preset("Soft Tissue"))
        preset_card.add_widget(soft_btn)
        
        xray_btn = SpecKitButton("💫 X-ray")
        xray_btn.clicked.connect(lambda: self.on_preset("X-ray"))
        preset_card.add_widget(xray_btn)
        
        layout.addWidget(preset_card)
        
        # Tools Card
        tools_card = SpecKitCard("Tools")
        
        clip_btn = SpecKitButton("✂️ Clipping Planes")
        clip_btn.clicked.connect(self.on_clipping)
        tools_card.add_widget(clip_btn)
        
        snap_btn = SpecKitButton("📸 Snapshot")
        snap_btn.clicked.connect(self.on_snapshot)
        tools_card.add_widget(snap_btn)
        
        layout.addWidget(tools_card)
        
        # Save Card
        save_card = SpecKitCard("Project")
        
        save_btn = SpecKitButton("💾 Save Session")
        save_btn.clicked.connect(self.on_save_session)
        save_card.add_widget(save_btn)
        
        layout.addWidget(save_card)
        
        # Add stretch
        layout.addStretch()
        
        # Apply theme
        self.setStyleSheet(SpecKitTheme.get_stylesheet())
        
        central.setLayout(layout)
    
    def on_load_clicked(self):
        """Handle load volume"""
        print("Load Volume clicked")
    
    def on_load_seg_clicked(self):
        """Handle load segmentation"""
        print("Load Segmentation clicked")
    
    def on_preset(self, preset_name):
        """Handle preset selection"""
        print(f"Preset selected: {preset_name}")
    
    def on_clipping(self):
        """Handle clipping"""
        print("Clipping Planes clicked")
    
    def on_snapshot(self):
        """Handle snapshot"""
        print("Snapshot clicked")
    
    def on_save_session(self):
        """Handle save session"""
        print("Save Session clicked")

def main():
    """Run custom UI"""
    app = QApplication(sys.argv)
    ui = CustomViewerUI()
    ui.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
```

**Run:** `python example_custom_ui.py`

---

## 📍 Example 5: Slice Bookmarks

**File:** `example_slice_nodes.py`

```python
#!/usr/bin/env python3
"""
Create and manage slice bookmarks
"""

from magic_viewer.slice_nodes import SliceNode, SliceNodeManager

def main():
    """Manage slice bookmarks"""
    
    print("Creating slice bookmark manager...")
    manager = SliceNodeManager()
    
    # Create different slice views
    slices = [
        SliceNode("Axial Base", "axial", (0, 0, 0)),
        SliceNode("Axial Mid", "axial", (0, 0, 50)),
        SliceNode("Coronal Front", "coronal", (0, 0, 0)),
        SliceNode("Sagittal Side", "sagittal", (0, 0, 0)),
    ]
    
    # Add to manager
    for slice_node in slices:
        manager.add_node(slice_node)
        print(f"  ✓ Added: {slice_node.label}")
    
    print(f"\n✓ Total slices: {len(manager.get_all_nodes())}")
    
    # Display all slices
    print("\nAll slices:")
    for i, node in enumerate(manager.get_all_nodes()):
        status = "visible" if node.visible else "hidden"
        print(f"  [{i}] {node.label} ({node.orientation}) - {status}")
    
    # Toggle visibility
    print("\nToggling slice 0 visibility...")
    manager.toggle_visibility(0)
    first_node = manager.get_all_nodes()[0]
    status = "visible" if first_node.visible else "hidden"
    print(f"  Slice 0 is now: {status}")
    
    # Remove a slice
    print("\nRemoving slice 2...")
    manager.remove_node(2)
    print(f"  Remaining slices: {len(manager.get_all_nodes())}")
    
    # Export to dictionary (for saving)
    print("\nExporting first slice to dictionary...")
    slice_dict = manager.get_all_nodes()[0].to_dict()
    print(f"  {slice_dict}")
    
    # Restore from dictionary
    print("\nRestoring from dictionary...")
    restored = SliceNode.from_dict(slice_dict)
    print(f"  Restored: {restored.label} ({restored.orientation})")

if __name__ == "__main__":
    main()
```

**Run:** `python example_slice_nodes.py`

---

## 🎨 Example 6: Theme Customization

**File:** `example_theme.py`

```python
#!/usr/bin/env python3
"""
Customize and use theme colors
"""

from magic_viewer.spec_kit_integration import SpecKitTheme

def main():
    """Display theme information"""
    
    print("="*50)
    print("SPEC KIT THEME REFERENCE")
    print("="*50)
    
    # Display all colors
    print("\n🎨 COLOR PALETTE:")
    print("-" * 50)
    colors = SpecKitTheme.COLORS
    for name, hex_color in colors.items():
        print(f"  {name:20} {hex_color}")
    
    # Display typography
    print("\n📝 TYPOGRAPHY:")
    print("-" * 50)
    fonts = SpecKitTheme.FONTS
    for style, font_info in fonts.items():
        font_name, size, weight = font_info
        weight_str = "Bold" if weight == 75 else "Normal"
        print(f"  {style:15} {font_name} {size}px {weight_str}")
    
    # Access specific colors
    print("\n🔍 ACCESSING COLORS:")
    print("-" * 50)
    primary = SpecKitTheme.get_color("primary")
    print(f"  Primary Color: {primary}")
    
    success = SpecKitTheme.get_color("success")
    print(f"  Success Color: {success}")
    
    error = SpecKitTheme.get_color("error")
    print(f"  Error Color: {error}")
    
    # Access fonts
    print("\n📖 ACCESSING FONTS:")
    print("-" * 50)
    heading_font = SpecKitTheme.get_font("heading")
    print(f"  Heading Font: {heading_font.family()} {heading_font.pointSize()}pt")
    
    body_font = SpecKitTheme.get_font("body")
    print(f"  Body Font: {body_font.family()} {body_font.pointSize()}pt")
    
    # Display stylesheet info
    print("\n🎨 STYLESHEET:")
    print("-" * 50)
    stylesheet = SpecKitTheme.get_stylesheet()
    print(f"  Stylesheet length: {len(stylesheet)} characters")
    print(f"  Ready to apply to QApplication!")

if __name__ == "__main__":
    main()
```

**Run:** `python example_theme.py`

---

## 📊 Example 7: Complete Integration

**File:** `example_complete.py`

```python
#!/usr/bin/env python3
"""
Complete Magic Viewer integration example
Combines multiple modules for full functionality
"""

from magic_viewer.viewer_core import ViewerCore
from magic_viewer.view_presets import ViewPresets
from magic_viewer.loader import FileLoader
from magic_viewer.session_state import SessionState
from magic_viewer.slice_nodes import SliceNode, SliceNodeManager
from magic_viewer.clipping import ClippingTool

def main():
    """Complete workflow example"""
    
    print("="*60)
    print("MAGIC VIEWER - COMPLETE WORKFLOW")
    print("="*60)
    
    # 1. Initialize components
    print("\n[1] Initializing components...")
    viewer = ViewerCore()
    session = SessionState()
    slice_manager = SliceNodeManager()
    clipping = ClippingTool(viewer)
    print("  ✓ Components initialized")
    
    # 2. Set session info
    print("\n[2] Creating session...")
    session.session_name = "Brain Tumor Case"
    session.volume_path = "brain_mri.nrrd"
    session.add_segmentation("tumor_mask.stl")
    session.add_segmentation("ventricles.stl")
    session.active_preset = "Soft Tissue"
    print(f"  ✓ Session: {session.session_name}")
    
    # 3. Load volume
    print("\n[3] Loading volume...")
    print(f"  Loading: {session.volume_path}")
    # volume_data = FileLoader.load_volume(session.volume_path)
    # print("  ✓ Volume loaded")
    
    # 4. Apply preset
    print("\n[4] Applying preset...")
    preset = ViewPresets.get_all()
    print(f"  Available presets: {len(preset)}")
    active = ViewPresets.SOFT_TISSUE
    print(f"  Active: {active['name']}")
    print(f"  Window Level: {active['window_level']}")
    
    # 5. Create slice bookmarks
    print("\n[5] Creating slice bookmarks...")
    bookmarks = [
        SliceNode("Tumor Location", "axial", (0, 0, 25)),
        SliceNode("Normal Tissue", "coronal", (0, -50, 0)),
        SliceNode("Ventricle View", "axial", (0, 0, 0)),
    ]
    
    for bookmark in bookmarks:
        slice_manager.add_node(bookmark)
        session.add_slice_node(bookmark)
        print(f"  ✓ Bookmark: {bookmark.label}")
    
    # 6. Add clipping
    print("\n[6] Setting up clipping...")
    clipping.add_clip_plane((0, 0, 0), (1, 0, 0))
    print("  ✓ Clip plane added")
    
    # 7. Display session info
    print("\n[7] Session Summary:")
    print(f"  Name: {session.session_name}")
    print(f"  Volume: {session.volume_path}")
    print(f"  Segmentations: {len(session.segmentations)}")
    print(f"  Slice Bookmarks: {len(session.slice_nodes)}")
    print(f"  Active Preset: {session.active_preset}")
    print(f"  Clipping Planes: {len(clipping.clip_planes)}")
    
    # 8. Save session
    print("\n[8] Saving session...")
    output_file = "brain_tumor_session.magic_session.json"
    session.save_session(output_file)
    print(f"  ✓ Session saved: {output_file}")
    
    print("\n" + "="*60)
    print("✓ WORKFLOW COMPLETE")
    print("="*60)

if __name__ == "__main__":
    main()
```

**Run:** `python example_complete.py`

---

## 🚀 How to Use Examples

1. **Copy example file to your project root**
2. **Make sure you're in the virtual environment**
3. **Run with Python:**
   ```bash
   python example_name.py
   ```

---

## 📝 Notes

- Examples assume files exist (adapt paths as needed)
- Some examples may require input files
- Check documentation for full method signatures
- Examples use mock data where appropriate

---

**All examples are ready to use!**

