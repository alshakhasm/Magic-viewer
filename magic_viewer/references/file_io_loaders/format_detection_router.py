"""
Medical Image Format Detection & Loader Router
═══════════════════════════════════════════════════════════════════════════════

Automatically detect file format and route to appropriate loader.
Handles DICOM, NIfTI, NRRD, STL, VTK with graceful error handling.

PURPOSE: Learn unified loading interface
LICENSE: MIT (Free to use and modify)

═══════════════════════════════════════════════════════════════════════════════
"""

import os
from typing import Tuple, Optional, Dict, Any
import vtk

# ─────────────────────────────────────────────────────────────────────────────
# FORMAT DETECTION
# ─────────────────────────────────────────────────────────────────────────────

class FileFormatDetector:
    """Detect file format by extension and magic bytes."""
    
    @staticmethod
    def detect_format(filepath: str) -> str:
        """
        Detect file format.
        
        Returns: 'dicom', 'nifti', 'nrrd', 'stl', 'vtk', 'unknown'
        """
        if not os.path.exists(filepath):
            return 'unknown'
        
        filename = os.path.basename(filepath).lower()
        
        # Check by extension
        if filename.endswith(('.nii', '.nii.gz')):
            return 'nifti'
        elif filename.endswith('.nrrd') or filename.endswith('.seg.nrrd'):
            return 'nrrd'
        elif filename.endswith('.stl') or filename.endswith('.stla'):
            return 'stl'
        elif filename.endswith('.vtk'):
            return 'vtk'
        elif filename.endswith('.dcm') or filename.endswith('.dicom'):
            return 'dicom'
        
        # Check by magic bytes
        return FileFormatDetector._detect_by_magic(filepath)
    
    @staticmethod
    def _detect_by_magic(filepath: str) -> str:
        """Detect format by file header."""
        try:
            with open(filepath, 'rb') as f:
                magic = f.read(10)
            
            # DICOM: bytes 128-131 = 'DICM'
            if len(magic) > 4 and magic[4:8] == b'DICM':
                return 'dicom'
            
            # NIfTI: 'NIfTI'
            if b'NIfTI' in magic or b'n+1' in magic or b'n+2' in magic:
                return 'nifti'
            
            # STL: ASCII 'solid' or binary
            if b'solid' in magic:
                return 'stl'
            
            # VTK: '# vtk'
            if b'# vtk' in magic:
                return 'vtk'
            
            return 'unknown'
        except:
            return 'unknown'


# ─────────────────────────────────────────────────────────────────────────────
# UNIFIED LOADER INTERFACE
# ─────────────────────────────────────────────────────────────────────────────

class MedicalImageLoader:
    """
    Unified loader for all medical image formats.
    
    PATTERN: Strategy pattern for format-specific loading
    """
    
    def __init__(self, filepath: str):
        """Initialize loader."""
        self.filepath = filepath
        self.format = FileFormatDetector.detect_format(filepath)
        self.data = None
        self.metadata = {}
        self.origin = None
        self.spacing = None
    
    def load(self) -> bool:
        """
        Load file using appropriate loader.
        
        Returns: True if successful
        """
        try:
            if self.format == 'dicom':
                return self._load_dicom()
            elif self.format == 'nifti':
                return self._load_nifti()
            elif self.format == 'nrrd':
                return self._load_nrrd()
            elif self.format == 'stl':
                return self._load_stl()
            elif self.format == 'vtk':
                return self._load_vtk()
            else:
                print(f"Unknown format: {self.format}")
                return False
        except Exception as e:
            print(f"Error loading file: {e}")
            return False
    
    def _load_dicom(self) -> bool:
        """Load DICOM (single file or series)."""
        import os
        
        path = self.filepath
        
        # If directory, load series
        if os.path.isdir(path):
            reader = vtk.vtkDICOMImageReader()
            reader.SetDirectoryName(path)
        else:
            # Single file - need to find series
            dir_path = os.path.dirname(path)
            reader = vtk.vtkDICOMImageReader()
            reader.SetDirectoryName(dir_path)
        
        reader.Update()
        self.data = reader.GetOutput()
        self.metadata['format'] = 'dicom'
        return True
    
    def _load_nifti(self) -> bool:
        """Load NIfTI (.nii, .nii.gz)."""
        import nibabel as nib
        import numpy as np
        from vtk.util import numpy_support
        
        img = nib.load(self.filepath)
        data_array = img.get_fdata()
        affine = img.affine
        
        # Create vtkImageData
        vtk_image = vtk.vtkImageData()
        
        # Set dimensions
        dims = data_array.shape
        vtk_image.SetDimensions(dims[0], dims[1], dims[2])
        
        # Set spacing (voxel size)
        voxel_size = np.linalg.norm(affine[:3, :3], axis=0)
        vtk_image.SetSpacing(voxel_size[0], voxel_size[1], voxel_size[2])
        
        # Set origin
        origin = affine[:3, 3]
        vtk_image.SetOrigin(origin[0], origin[1], origin[2])
        
        # Set data
        vtk_array = numpy_support.numpy_to_vtk(
            np.asfortranarray(data_array).ravel(), 
            deep=True
        )
        vtk_array.SetNumberOfComponents(1)
        vtk_image.GetPointData().SetScalars(vtk_array)
        
        self.data = vtk_image
        self.metadata['format'] = 'nifti'
        self.metadata['orientation'] = str(nib.aff2axcodes(affine))
        return True
    
    def _load_nrrd(self) -> bool:
        """Load NRRD file."""
        reader = vtk.vtkNrrdReader()
        reader.SetFileName(self.filepath)
        reader.Update()
        self.data = reader.GetOutput()
        self.metadata['format'] = 'nrrd'
        return True
    
    def _load_stl(self) -> bool:
        """Load STL file."""
        reader = vtk.vtkSTLReader()
        reader.SetFileName(self.filepath)
        reader.Update()
        self.data = reader.GetOutput()
        self.metadata['format'] = 'stl'
        return True
    
    def _load_vtk(self) -> bool:
        """Load VTK file."""
        reader = vtk.vtkDataSetReader()
        reader.SetFileName(self.filepath)
        reader.Update()
        self.data = reader.GetOutput()
        self.metadata['format'] = 'vtk'
        return True
    
    def get_data(self) -> Any:
        """Get loaded data (vtkImageData or vtkPolyData)."""
        return self.data
    
    def get_metadata(self) -> Dict:
        """Get metadata dict."""
        return self.metadata
    
    def is_volume(self) -> bool:
        """Check if data is volumetric (vtkImageData)."""
        return isinstance(self.data, vtk.vtkImageData)
    
    def is_surface(self) -> bool:
        """Check if data is surface (vtkPolyData)."""
        return isinstance(self.data, vtk.vtkPolyData)


# ─────────────────────────────────────────────────────────────────────────────
# VALIDATION LAYER
# ─────────────────────────────────────────────────────────────────────────────

class FileValidator:
    """Validate files before loading."""
    
    @staticmethod
    def validate(filepath: str) -> Tuple[bool, str]:
        """
        Validate file for loading.
        
        Returns: (is_valid, error_message)
        """
        # Check exists
        if not os.path.exists(filepath):
            return False, f"File not found: {filepath}"
        
        # Check readable
        if not os.access(filepath, os.R_OK):
            return False, "File not readable (permission denied)"
        
        # Check size
        file_size = os.path.getsize(filepath)
        if file_size == 0:
            return False, "File is empty"
        
        if file_size > 1e9:  # > 1GB
            print(f"Warning: File is large ({file_size/1e9:.1f}GB), loading may be slow")
        
        # Detect format
        file_format = FileFormatDetector.detect_format(filepath)
        if file_format == 'unknown':
            return False, f"Unknown file format: {filepath}"
        
        return True, f"Valid {file_format} file"


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE USAGE
# ─────────────────────────────────────────────────────────────────────────────

def example_load_any_format():
    """Example: Load file of any format."""
    print("\nExample: Load Any Format")
    print("─" * 50)
    
    files = [
        "/path/to/scan.dcm",      # DICOM
        "/path/to/brain.nii.gz",  # NIfTI
        "/path/to/lung.nrrd",     # NRRD
        "/path/to/mesh.stl",      # STL
    ]
    
    for filepath in files:
        print(f"\nLoading: {filepath}")
        
        # Validate
        is_valid, message = FileValidator.validate(filepath)
        if not is_valid:
            print(f"  ✗ {message}")
            continue
        
        print(f"  ✓ {message}")
        
        # Detect format
        file_format = FileFormatDetector.detect_format(filepath)
        print(f"  Format: {file_format}")
        
        # Load
        loader = MedicalImageLoader(filepath)
        if loader.load():
            print(f"  ✓ Loaded successfully")
            if loader.is_volume():
                dims = loader.data.GetDimensions()
                print(f"    Volume: {dims}")
            elif loader.is_surface():
                points = loader.data.GetNumberOfPoints()
                print(f"    Surface: {points} points")
        else:
            print(f"  ✗ Failed to load")


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("FORMAT DETECTION & LOADING ROUTER - REFERENCE")
    print("=" * 50)
    print("=" * 50 + "\n")
