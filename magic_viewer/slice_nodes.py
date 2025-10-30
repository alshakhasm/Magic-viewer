"""
SliceNode system - Save slice views as 3D plane nodes
"""


class SliceNode:
    """Represents a saved slice view rendered as 2D plane in 3D space"""

    def __init__(self, label="", orientation="axial", position=(0, 0, 0)):
        self.label = label
        self.orientation = orientation  # axial, coronal, sagittal, oblique
        self.position = position
        self.visible = True
        self.thumbnail = None

    def to_dict(self):
        """Export SliceNode as dictionary for session save"""
        return {
            "label": self.label,
            "orientation": self.orientation,
            "position": self.position,
            "visible": self.visible,
        }

    @staticmethod
    def from_dict(data):
        """Create SliceNode from dictionary"""
        node = SliceNode(
            label=data.get("label", ""),
            orientation=data.get("orientation", "axial"),
            position=tuple(data.get("position", (0, 0, 0))),
        )
        node.visible = data.get("visible", True)
        return node


class SliceNodeManager:
    """Manage collection of slice nodes"""

    def __init__(self):
        self.nodes = []

    def add_node(self, node):
        """Add slice node"""
        self.nodes.append(node)

    def remove_node(self, index):
        """Remove slice node by index"""
        if 0 <= index < len(self.nodes):
            self.nodes.pop(index)

    def toggle_visibility(self, index):
        """Toggle slice node visibility"""
        if 0 <= index < len(self.nodes):
            self.nodes[index].visible = not self.nodes[index].visible

    def get_all_nodes(self):
        """Get all slice nodes"""
        return self.nodes
