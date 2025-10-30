# Transfer Function Loader
# SOURCE: PyVista Documentation + VTK Examples
# PURPOSE: Learn how to load and apply transfer functions in VTK
# ADAPTED FOR: Magic Viewer preset system

import json
import numpy as np
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction, vtkPiecewiseFunction


class TransferFunctionLoader:
    """Load and apply transfer functions from JSON configuration"""
    
    @staticmethod
    def load_from_json(json_path):
        """Load transfer function configuration from JSON file"""
        with open(json_path, 'r') as f:
            config = json.load(f)
        return config
    
    @staticmethod
    def create_color_transfer_function(config):
        """Create VTK color transfer function from config"""
        ctf = vtkColorTransferFunction()
        
        points = config.get('color_transfer_function', {}).get('points', [])
        for point in points:
            intensity = point['intensity']
            color = point['color']  # [r, g, b] normalized 0-1
            ctf.AddRGBPoint(intensity, color[0], color[1], color[2])
        
        return ctf
    
    @staticmethod
    def create_opacity_transfer_function(config):
        """Create VTK opacity (piecewise) function from config"""
        otf = vtkPiecewiseFunction()
        
        points = config.get('opacity_transfer_function', {}).get('points', [])
        for point in points:
            intensity = point['intensity']
            opacity = point['opacity']
            otf.AddPoint(intensity, opacity)
        
        return otf
    
    @staticmethod
    def apply_to_mapper(mapper, json_path):
        """Load and apply transfer functions to VTK mapper"""
        config = TransferFunctionLoader.load_from_json(json_path)
        
        # Create transfer functions
        ctf = TransferFunctionLoader.create_color_transfer_function(config)
        otf = TransferFunctionLoader.create_opacity_transfer_function(config)
        
        # Apply to mapper
        mapper.SetLookupTable(ctf)
        mapper.SetScalarOpacityFunction(otf)
        
        # Apply volume properties
        props = config.get('volume_properties', {})
        if props:
            # Set window/level
            window_width = props.get('window_width', 256)
            window_level = props.get('window_level', 128)
            mapper.SetScalarWindowWidth(window_width)
            mapper.SetScalarWindowLevel(window_level)
        
        return mapper


# EXAMPLE USAGE:
"""
# Load bone preset
loader = TransferFunctionLoader()
config = loader.load_from_json('bone_tf.json')

# Create transfer functions
ctf = loader.create_color_transfer_function(config)
otf = loader.create_opacity_transfer_function(config)

# Apply to VTK volume mapper
mapper.SetLookupTable(ctf)
mapper.SetScalarOpacityFunction(otf)

# Or use convenience method
loader.apply_to_mapper(mapper, 'bone_tf.json')
"""
