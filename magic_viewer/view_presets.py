"""
View presets for surgical visualization
Presets: Bone, Soft Tissue, Airway (MinIP), X-ray (MIP), Edge Pop
"""


class ViewPresets:
    """Predefined visualization presets"""

    BONE = {
        "name": "Bone",
        "window_level": 400,
        "window_width": 1500,
        "opacity": 1.0,
    }

    SOFT_TISSUE = {
        "name": "Soft Tissue",
        "window_level": 50,
        "window_width": 400,
        "opacity": 1.0,
    }

    AIRWAY = {
        "name": "Airway (MinIP)",
        "window_level": -500,
        "window_width": 1500,
        "opacity": 1.0,
        "render_type": "minip",
    }

    XRAY = {
        "name": "X-ray (MIP)",
        "window_level": 100,
        "window_width": 1000,
        "opacity": 1.0,
        "render_type": "mip",
    }

    EDGE_POP = {
        "name": "Edge Pop",
        "window_level": 100,
        "window_width": 800,
        "opacity": 0.8,
        "edge_enhancement": True,
    }

    @staticmethod
    def get_all():
        """Return all available presets"""
        return [
            ViewPresets.BONE,
            ViewPresets.SOFT_TISSUE,
            ViewPresets.AIRWAY,
            ViewPresets.XRAY,
            ViewPresets.EDGE_POP,
        ]
