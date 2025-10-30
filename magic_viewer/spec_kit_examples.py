"""
Example: Using Spec Kit components in Magic Viewer modules
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout
from spec_kit_integration import (
    SpecKitButton,
    SpecKitLabel,
    SpecKitCard,
    SpecKitTheme,
)


class ExamplePresetPanel(QWidget):
    """Example: Preset selection panel using Spec Kit components"""

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """Setup preset panel with Spec Kit components"""
        layout = QVBoxLayout()

        # Title
        title = SpecKitLabel("View Presets", style="heading")
        layout.addWidget(title)

        # Preset buttons
        presets = [
            ("Bone", "bone_preset"),
            ("Soft Tissue", "soft_preset"),
            ("Airway (MinIP)", "airway_preset"),
            ("X-ray (MIP)", "xray_preset"),
            ("Edge Pop", "edge_preset"),
        ]

        buttons_layout = QVBoxLayout()
        for preset_name, preset_id in presets:
            btn = SpecKitButton(f"🎯 {preset_name}")
            btn.setObjectName(preset_id)
            buttons_layout.addWidget(btn)

        layout.addLayout(buttons_layout)
        self.setLayout(layout)


class ExampleToolsPanel(QWidget):
    """Example: Tools panel with Spec Kit card components"""

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """Setup tools panel with Spec Kit cards"""
        layout = QVBoxLayout()

        # Clipping Tools Card
        clipping_card = SpecKitCard("Clipping Tools")
        add_plane_btn = SpecKitButton("➕ Add Plane")
        add_box_btn = SpecKitButton("📦 Add Box")
        clipping_card.add_widget(add_plane_btn)
        clipping_card.add_widget(add_box_btn)
        layout.addWidget(clipping_card)

        # Slice Nodes Card
        slice_card = SpecKitCard("Slice Bookmarks")
        save_slice_btn = SpecKitButton("📍 Save Slice Node")
        manage_slice_btn = SpecKitButton("📋 Manage Slices")
        slice_card.add_widget(save_slice_btn)
        slice_card.add_widget(manage_slice_btn)
        layout.addWidget(slice_card)

        # Export Card
        export_card = SpecKitCard("Export")
        screenshot_btn = SpecKitButton("📸 Screenshot")
        export_stl_btn = SpecKitButton("💾 Export STL")
        export_card.add_widget(screenshot_btn)
        export_card.add_widget(export_stl_btn)
        layout.addWidget(export_card)

        layout.addStretch()
        self.setLayout(layout)


class ExampleThemeShowcase(QWidget):
    """Example: Showcase all Spec Kit colors and styles"""

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """Display theme colors and typography"""
        layout = QVBoxLayout()

        # Typography examples
        title = SpecKitLabel("Typography Examples", style="heading")
        layout.addWidget(title)

        styles = ["display", "heading", "subheading", "body", "small"]
        for style in styles:
            label = SpecKitLabel(f"This is {style} text", style=style)
            layout.addWidget(label)

        layout.addSpacing(20)

        # Color examples
        colors_title = SpecKitLabel("Color Palette", style="heading")
        layout.addWidget(colors_title)

        colors = SpecKitTheme.COLORS
        for color_name, color_hex in colors.items():
            color_label = SpecKitLabel(f"■ {color_name}: {color_hex}")
            layout.addWidget(color_label)

        layout.addStretch()
        self.setLayout(layout)


def get_accent_color():
    """Helper: Get accent color from theme"""
    return SpecKitTheme.get_color("accent")


def get_primary_color():
    """Helper: Get primary color from theme"""
    return SpecKitTheme.get_color("primary")


def create_themed_stylesheet(base_color="primary"):
    """Helper: Create custom stylesheet with theme color"""
    color = SpecKitTheme.get_color(base_color)
    return f"""
    QWidget {{
        background-color: #2d2d2d;
        border: 2px solid {color};
        border-radius: 6px;
    }}
    """


# Example usage in other modules:
# from spec_kit_integration import SpecKitButton, SpecKitTheme
#
# def create_viewer_controls():
#     btn = SpecKitButton("Load Volume")
#     color = SpecKitTheme.get_color("success")  # Get success color
#     return btn
