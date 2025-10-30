"""
Camera management - Save and recall view angles
"""


class CameraManager:
    """Manage camera positions and view angles"""

    def __init__(self):
        self.saved_views = {}

    def save_view(self, name, camera_position, focal_point, view_up):
        """Save current camera view with a name"""
        self.saved_views[name] = {
            "position": camera_position,
            "focal_point": focal_point,
            "view_up": view_up,
        }

    def load_view(self, name):
        """Load a saved camera view"""
        return self.saved_views.get(name)

    def delete_view(self, name):
        """Delete a saved camera view"""
        if name in self.saved_views:
            del self.saved_views[name]

    def get_all_views(self):
        """Get all saved camera views"""
        return list(self.saved_views.keys())
