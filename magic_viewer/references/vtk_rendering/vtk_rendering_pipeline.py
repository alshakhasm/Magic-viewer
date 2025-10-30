"""
VTK Rendering Pipeline - Reference Implementation
═══════════════════════════════════════════════════════════════════════════════

Complete professional VTK rendering setup with volume rendering, lighting,
camera management, and interactive controls for medical imaging.

PURPOSE: Learn complete VTK rendering architecture
LICENSE: MIT (Free to use and modify)

═══════════════════════════════════════════════════════════════════════════════
"""

import vtk
import numpy as np
from typing import Tuple, Optional

# ─────────────────────────────────────────────────────────────────────────────
# PART 1: VTK RENDERING PIPELINE SETUP
# ─────────────────────────────────────────────────────────────────────────────

class VTKVolumRenderingPipeline:
    """
    Complete VTK volume rendering pipeline.
    
    Pipeline: Volume Data → Mapper → Actor → Renderer → RenderWindow
    
    LEARNING POINTS:
    • Volume mapper converts 3D data to 2D display
    • Volume property controls color/opacity
    • Renderer manages actors and lighting
    • RenderWindow displays result
    • RenderWindowInteractor handles user input
    """
    
    def __init__(self, volume_data: vtk.vtkImageData):
        """
        Initialize rendering pipeline.
        
        Args:
            volume_data: vtkImageData volume to render
        """
        self.volume_data = volume_data
        
        # Create mapper
        self.mapper = vtk.vtkVolumeRayCastMapper()
        self.mapper.SetInputData(volume_data)
        
        # Create volume property (color/opacity)
        self.volume_property = vtk.vtkVolumeProperty()
        self._setup_default_properties()
        
        # Create volume actor
        self.volume = vtk.vtkVolume()
        self.volume.SetMapper(self.mapper)
        self.volume.SetProperty(self.volume_property)
        
        # Create renderer
        self.renderer = vtk.vtkRenderer()
        self.renderer.AddViewProp(self.volume)
        self.renderer.SetBackground(0.1, 0.1, 0.1)  # Dark gray background
        
        # Create render window
        self.render_window = vtk.vtkRenderWindow()
        self.render_window.AddRenderer(self.renderer)
        self.render_window.SetSize(800, 600)
        self.render_window.SetWindowName("Medical Imaging Viewer")
        
        # Create interactor
        self.interactor = vtk.vtkRenderWindowInteractor()
        self.interactor.SetRenderWindow(self.render_window)
        self._setup_interactor_style()
        
        print("✓ VTK Rendering Pipeline initialized")
    
    def _setup_default_properties(self):
        """Setup default volume rendering properties."""
        # Lighting
        self.volume_property.SetAmbient(0.3)
        self.volume_property.SetDiffuse(0.6)
        self.volume_property.SetSpecular(0.3)
        self.volume_property.SetSpecularPower(4.0)
        
        # Shading
        self.volume_property.ShadeOn()
        
        # Interpolation (linear = better quality, slower)
        self.volume_property.SetInterpolationTypeToLinear()
    
    def _setup_interactor_style(self):
        """Setup mouse and keyboard controls."""
        style = vtk.vtkInteractorStyleTrackballCamera()
        self.interactor.SetInteractorStyle(style)
        
        # Mouse controls
        self.interactor.AddObserver('KeyPressEvent', self._on_key_press)
    
    def _on_key_press(self, obj, event):
        """Handle keyboard input."""
        key = obj.GetKeySym()
        
        if key == 'r':
            self.reset_camera()
        elif key == 'f':
            self.fit_to_volume()
        elif key == 's':
            self.save_screenshot()
    
    def set_color_transfer_function(self, ctf: vtk.vtkColorTransferFunction):
        """Set color transfer function."""
        self.volume_property.SetColor(ctf)
    
    def set_opacity_transfer_function(self, otf: vtk.vtkPiecewiseFunction):
        """Set opacity transfer function."""
        self.volume_property.SetScalarOpacity(otf)
    
    def reset_camera(self):
        """Reset camera to default view."""
        self.renderer.ResetCamera()
        self.render_window.Render()
    
    def fit_to_volume(self):
        """Fit camera to volume."""
        self.renderer.ResetCamera()
        bounds = self.volume.GetBounds()
        
        # Calculate center
        center = tuple((bounds[i*2] + bounds[i*2+1]) / 2 for i in range(3))
        
        # Set camera focal point
        camera = self.renderer.GetActiveCamera()
        camera.SetFocalPoint(center)
        
        self.render_window.Render()
    
    def save_screenshot(self, filename: str = "screenshot.png"):
        """Save screenshot to file."""
        writer = vtk.vtkPNGWriter()
        writer.SetFileName(filename)
        
        filter = vtk.vtkWindowToImageFilter()
        filter.SetInput(self.render_window)
        filter.Update()
        
        writer.SetInputConnection(filter.GetOutputPort())
        writer.Write()
        print(f"✓ Screenshot saved: {filename}")
    
    def render(self):
        """Render and start interaction."""
        self.renderer.ResetCamera()
        self.render_window.Render()
    
    def start_interaction(self):
        """Start interactive rendering."""
        self.interactor.Initialize()
        self.interactor.Start()
    
    def get_renderer(self) -> vtk.vtkRenderer:
        """Get renderer for custom modifications."""
        return self.renderer
    
    def get_render_window(self) -> vtk.vtkRenderWindow:
        """Get render window."""
        return self.render_window


# ─────────────────────────────────────────────────────────────────────────────
# PART 2: CAMERA MANAGEMENT
# ─────────────────────────────────────────────────────────────────────────────

class CameraManager:
    """
    Manage camera position, orientation, and presets.
    
    LEARNING POINTS:
    • Camera defines viewing angle
    • Focal point = where camera looks
    • Position = where camera is located
    • Up vector = which way is "up"
    """
    
    def __init__(self, renderer: vtk.vtkRenderer):
        """Initialize camera manager."""
        self.renderer = renderer
        self.camera = renderer.GetActiveCamera()
        self.presets = {}
        self._create_standard_presets()
    
    def _create_standard_presets(self):
        """Create standard medical imaging views."""
        self.presets = {
            'axial': {'distance': 100, 'elevation': 0, 'azimuth': 0},
            'sagittal': {'distance': 100, 'elevation': 0, 'azimuth': 90},
            'coronal': {'distance': 100, 'elevation': 90, 'azimuth': 0},
            'oblique': {'distance': 100, 'elevation': 45, 'azimuth': 45},
        }
    
    def apply_preset(self, preset_name: str):
        """Apply a camera preset."""
        if preset_name not in self.presets:
            print(f"Unknown preset: {preset_name}")
            return
        
        preset = self.presets[preset_name]
        bounds = self.renderer.ComputeVisiblePropBounds()
        center = tuple((bounds[i*2] + bounds[i*2+1]) / 2 for i in range(3))
        
        # Set focal point
        self.camera.SetFocalPoint(center)
        
        # Calculate position using spherical coordinates
        distance = preset['distance']
        elevation = np.radians(preset['elevation'])
        azimuth = np.radians(preset['azimuth'])
        
        x = center[0] + distance * np.cos(elevation) * np.sin(azimuth)
        y = center[1] + distance * np.sin(elevation)
        z = center[2] + distance * np.cos(elevation) * np.cos(azimuth)
        
        self.camera.SetPosition(x, y, z)
        self.camera.SetViewUp(0, 1, 0)
        
        print(f"✓ Camera preset applied: {preset_name}")
    
    def save_camera_state(self) -> dict:
        """Save current camera state."""
        return {
            'position': self.camera.GetPosition(),
            'focal_point': self.camera.GetFocalPoint(),
            'view_up': self.camera.GetViewUp(),
            'distance': self.camera.GetDistance(),
            'view_angle': self.camera.GetViewAngle(),
        }
    
    def restore_camera_state(self, state: dict):
        """Restore saved camera state."""
        self.camera.SetPosition(*state['position'])
        self.camera.SetFocalPoint(*state['focal_point'])
        self.camera.SetViewUp(*state['view_up'])
        self.camera.SetViewAngle(state['view_angle'])


# ─────────────────────────────────────────────────────────────────────────────
# PART 3: LIGHTING SETUP
# ─────────────────────────────────────────────────────────────────────────────

class LightingManager:
    """
    Setup professional medical imaging lighting.
    
    LEARNING POINTS:
    • Headlight follows camera
    • Directional lights create shadows
    • Ambient light provides base illumination
    • Proper lighting critical for medical imaging
    """
    
    def __init__(self, renderer: vtk.vtkRenderer):
        """Initialize lighting manager."""
        self.renderer = renderer
        self._setup_default_lighting()
    
    def _setup_default_lighting(self):
        """Setup professional default lighting."""
        # Remove default lights
        self.renderer.RemoveAllLights()
        
        # Add headlight (follows camera)
        headlight = vtk.vtkLight()
        headlight.SetLightTypeToHeadlight()
        headlight.SetIntensity(0.8)
        self.renderer.AddLight(headlight)
        
        # Add ambient light (base illumination)
        # This is managed through actor properties, not lights
    
    def add_directional_light(self, 
                             position: Tuple[float, float, float],
                             color: Tuple[float, float, float] = (1, 1, 1),
                             intensity: float = 0.5):
        """Add directional light."""
        light = vtk.vtkLight()
        light.SetLightTypeToSceneLight()
        light.SetPosition(*position)
        light.SetColor(*color)
        light.SetIntensity(intensity)
        self.renderer.AddLight(light)
        print(f"✓ Added directional light at {position}")
    
    def add_spotlight(self,
                     position: Tuple[float, float, float],
                     focal_point: Tuple[float, float, float],
                     cone_angle: float = 30):
        """Add spotlight with cone."""
        light = vtk.vtkLight()
        light.SetLightTypeToSceneLight()
        light.SetPosition(*position)
        light.SetFocalPoint(*focal_point)
        light.SetConeAngle(cone_angle)
        self.renderer.AddLight(light)
        print(f"✓ Added spotlight at {position}")


# ─────────────────────────────────────────────────────────────────────────────
# PART 4: MINIMAL EXAMPLE
# ─────────────────────────────────────────────────────────────────────────────

def example_complete_rendering():
    """Example: Complete rendering pipeline."""
    print("\nExample: Complete VTK Rendering Pipeline")
    print("─" * 50)
    
    # Create sample volume
    volume_data = vtk.vtkImageData()
    volume_data.SetDimensions(100, 100, 100)
    volume_data.SetSpacing(1, 1, 1)
    
    # Create rendering pipeline
    pipeline = VTKVolumRenderingPipeline(volume_data)
    
    # Setup camera
    camera_mgr = CameraManager(pipeline.renderer)
    camera_mgr.apply_preset('axial')
    
    # Setup lighting
    lighting_mgr = LightingManager(pipeline.renderer)
    lighting_mgr.add_directional_light((100, 100, 100))
    
    # Render
    pipeline.render()
    print("✓ Rendering complete")


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("VTK RENDERING PIPELINE - REFERENCE")
    print("=" * 50)
    print("=" * 50 + "\n")
