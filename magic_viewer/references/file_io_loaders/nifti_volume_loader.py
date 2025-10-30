"""
NIfTI Volume Loader - Reference Implementation
═══════════════════════════════════════════════════════════════════════════════

Professional NIfTI (.nii, .nii.gz) loading with proper orientation handling,
affine transformation, and medical imaging conventions.

SOURCE: NIfTI format specification and nibabel documentation
PURPOSE: Learn NIfTI handling for medical image loading
LICENSE: MIT (Free to use and modify)

═══════════════════════════════════════════════════════════════════════════════
"""

import os
import numpy as np
import nibabel as nib
from typing import Dict, Tuple, Optional
import vtk
from vtk.util import numpy_support

# ─────────────────────────────────────────────────────────────────────────────
# PART 1: NIfTI BASICS AND ORIENTATION
# ─────────────────────────────────────────────────────────────────────────────

class NiFTILoader:
    """
    Load NIfTI volumes with proper orientation handling.
    
    LEARNING POINTS:
    • NIfTI files contain volume data + metadata
    • Affine matrix describes spatial orientation
    • Need to convert to RAS (Right-Anterior-Superior)
    • Different tools use different orientations (LPI, RAS, etc.)
    """
    
    def __init__(self, filepath: str):
        """
        Initialize NIfTI loader.
        
        Args:
            filepath: Path to .nii or .nii.gz file
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        
        self.filepath = filepath
        self.nifti_img = nib.load(filepath)
        self.data = self.nifti_img.get_fdata()
        self.affine = self.nifti_img.affine
        
        print(f"Loaded NIfTI: {filepath}")
        print(f"  Shape: {self.data.shape}")
        print(f"  Dtype: {self.data.dtype}")
        print(f"  Orientation: {nib.aff2axcodes(self.affine)}")
    
    def get_data(self) -> np.ndarray:
        """Get volume data as numpy array."""
        return self.data
    
    def get_affine(self) -> np.ndarray:
        """Get affine transformation matrix."""
        return self.affine
    
    def get_header(self) -> Dict:
        """Get NIfTI header information."""
        header = self.nifti_img.header
        
        return {
            'dim': tuple(header['dim']),
            'pixdim': tuple(header['pixdim']),
            'datatype': str(header.get_data_dtype()),
            'descrip': str(header['descrip']),
            'units_xyz': header.get_units(),
        }
    
    def get_voxel_size(self) -> Tuple[float, float, float]:
        """
        Extract voxel size in mm from affine.
        
        The diagonal of affine matrix contains voxel dimensions.
        """
        voxel_size = np.linalg.norm(self.affine[:3, :3], axis=0)
        return tuple(voxel_size)
    
    def get_orientation(self) -> str:
        """
        Get orientation code (LPI, RAS, etc.).
        
        LPI = Left-Posterior-Inferior (DICOM standard)
        RAS = Right-Anterior-Superior (neuroimaging standard)
        """
        return nib.aff2axcodes(self.affine)
    
    def reorient_to_ras(self) -> 'NiFTILoader':
        """
        Reorient volume to RAS orientation.
        
        RAS is the medical imaging standard (Right-Anterior-Superior).
        This ensures consistent orientation across different tools.
        """
        # Get canonical orientation
        ras_img = nib.as_closest_canonical(self.nifti_img)
        
        # Update data and affine
        self.data = ras_img.get_fdata()
        self.affine = ras_img.affine
        self.nifti_img = ras_img
        
        print(f"Reoriented to RAS: {nib.aff2axcodes(self.affine)}")
        return self
    
    def normalize_intensity(self) -> np.ndarray:
        """
        Normalize intensity values to 0-255 range.
        
        Useful for rendering and comparison across different modalities.
        """
        data_min = np.min(self.data)
        data_max = np.max(self.data)
        
        if data_max == data_min:
            normalized = np.zeros_like(self.data)
        else:
            normalized = (self.data - data_min) / (data_max - data_min) * 255
        
        normalized = normalized.astype(np.uint8)
        print(f"Normalized intensity: [{data_min:.2f}, {data_max:.2f}] → [0, 255]")
        
        return normalized
    
    def resample_to_isotropic(self, voxel_size: float = 1.0) -> np.ndarray:
        """
        Resample volume to isotropic voxels.
        
        Isotropic = equal spacing in all dimensions (X=Y=Z).
        Useful for consistent processing.
        
        Args:
            voxel_size: Target voxel size in mm
        """
        current_voxel = self.get_voxel_size()
        
        # Calculate zoom factors
        zoom = tuple(v / voxel_size for v in current_voxel)
        
        # Resample using scipy
        from scipy import ndimage
        resampled = ndimage.zoom(self.data, zoom, order=1)
        
        print(f"Resampled from {current_voxel} to isotropic {voxel_size} mm")
        print(f"  New shape: {resampled.shape}")
        
        return resampled


# ─────────────────────────────────────────────────────────────────────────────
# PART 2: CONVERT TO VTK
# ─────────────────────────────────────────────────────────────────────────────

class NiFTIToVTK:
    """
    Convert NIfTI volume to vtkImageData.
    
    LEARNING POINTS:
    • Proper axis ordering for VTK
    • Correct spacing and origin
    • Handle different data types
    """
    
    @staticmethod
    def to_vtk_image(nifti_loader: NiFTILoader) -> vtk.vtkImageData:
        """
        Convert NIfTI to vtkImageData.
        
        Args:
            nifti_loader: NiFTILoader instance
            
        Returns:
            vtkImageData with proper geometry
        """
        data = nifti_loader.get_data()
        affine = nifti_loader.get_affine()
        
        # Ensure data is in right memory order for VTK
        data_fortran = np.asfortranarray(data)
        
        # Create vtkImageData
        vtk_image = vtk.vtkImageData()
        
        # Set dimensions (VTK expects X, Y, Z)
        dims = data.shape
        vtk_image.SetDimensions(dims[0], dims[1], dims[2])
        
        # Extract voxel spacing from affine
        voxel_size = nifti_loader.get_voxel_size()
        vtk_image.SetSpacing(voxel_size[0], voxel_size[1], voxel_size[2])
        
        # Extract origin from affine
        origin = affine[:3, 3]
        vtk_image.SetOrigin(origin[0], origin[1], origin[2])
        
        # Convert data to VTK format
        vtk_array = numpy_support.numpy_to_vtk(data_fortran.ravel(), deep=True)
        vtk_array.SetNumberOfComponents(1)
        
        vtk_image.GetPointData().SetScalars(vtk_array)
        
        print(f"Converted to vtkImageData:")
        print(f"  Dimensions: {vtk_image.GetDimensions()}")
        print(f"  Spacing: {vtk_image.GetSpacing()}")
        print(f"  Origin: {vtk_image.GetOrigin()}")
        
        return vtk_image


# ─────────────────────────────────────────────────────────────────────────────
# PART 3: METADATA EXTRACTION
# ─────────────────────────────────────────────────────────────────────────────

class NiFTIMetadataExtractor:
    """
    Extract metadata from NIfTI files.
    
    LEARNING POINTS:
    • NIfTI stores medical metadata
    • Affine matrix = spatial reference frame
    • Units (mm, seconds, etc.)
    """
    
    def __init__(self, nifti_loader: NiFTILoader):
        """Initialize metadata extractor."""
        self.loader = nifti_loader
        self.header = nifti_loader.nifti_img.header
    
    def get_all_metadata(self) -> Dict:
        """Get comprehensive metadata."""
        return {
            'filename': os.path.basename(self.loader.filepath),
            'shape': self.loader.get_data().shape,
            'dtype': str(self.loader.get_data().dtype),
            'voxel_size': self.loader.get_voxel_size(),
            'orientation': self.loader.get_orientation(),
            'header': self.loader.get_header(),
            'affine': self.loader.get_affine().tolist(),
        }
    
    def print_summary(self):
        """Print human-readable metadata summary."""
        meta = self.get_all_metadata()
        
        print("\n" + "=" * 60)
        print("NIfTI File Summary")
        print("=" * 60)
        print(f"File: {meta['filename']}")
        print(f"Shape: {meta['shape']}")
        print(f"Data type: {meta['dtype']}")
        print(f"Voxel size: {meta['voxel_size']}")
        print(f"Orientation: {meta['orientation']}")
        print(f"Header description: {meta['header']['descrip']}")
        print("=" * 60 + "\n")


# ─────────────────────────────────────────────────────────────────────────────
# PART 4: VALIDATION AND ERROR HANDLING
# ─────────────────────────────────────────────────────────────────────────────

class NiFTIValidator:
    """
    Validate NIfTI files for integrity.
    
    LEARNING POINTS:
    • Check file format
    • Verify data integrity
    • Detect corrupted files
    """
    
    @staticmethod
    def validate(filepath: str) -> Tuple[bool, str]:
        """
        Validate NIfTI file.
        
        Returns:
            (is_valid, message)
        """
        try:
            # Check file exists
            if not os.path.exists(filepath):
                return False, f"File not found: {filepath}"
            
            # Check extension
            if not filepath.lower().endswith(('.nii', '.nii.gz')):
                return False, "File must be .nii or .nii.gz"
            
            # Try to load
            img = nib.load(filepath)
            
            # Check data
            data = img.get_fdata()
            if data.size == 0:
                return False, "Empty data array"
            
            if np.all(np.isnan(data)):
                return False, "All data is NaN"
            
            # Check affine
            affine = img.affine
            if np.linalg.det(affine[:3, :3]) == 0:
                return False, "Invalid affine matrix (singular)"
            
            return True, "Valid NIfTI file"
        
        except Exception as e:
            return False, f"Error validating file: {str(e)}"


# ─────────────────────────────────────────────────────────────────────────────
# PART 5: MINIMAL EXAMPLE
# ─────────────────────────────────────────────────────────────────────────────

def example_load_nifti():
    """Example: Load and process NIfTI file."""
    print("\nExample: Load NIfTI File")
    print("─" * 50)
    
    nifti_file = "/path/to/volume.nii.gz"
    
    # Validate
    is_valid, message = NiFTIValidator.validate(nifti_file)
    if not is_valid:
        print(f"Validation failed: {message}")
        return
    
    # Load
    loader = NiFTILoader(nifti_file)
    
    # Print metadata
    extractor = NiFTIMetadataExtractor(loader)
    extractor.print_summary()
    
    # Reorient to RAS
    loader.reorient_to_ras()
    
    # Normalize
    normalized = loader.normalize_intensity()
    print(f"Normalized shape: {normalized.shape}, dtype: {normalized.dtype}")
    
    # Convert to VTK
    vtk_image = NiFTIToVTK.to_vtk_image(loader)
    print(f"VTK volume created successfully")


def example_resample():
    """Example: Resample to isotropic voxels."""
    print("\nExample: Resample to Isotropic")
    print("─" * 50)
    
    nifti_file = "/path/to/volume.nii.gz"
    loader = NiFTILoader(nifti_file)
    
    print(f"Original voxel size: {loader.get_voxel_size()}")
    
    # Resample to 1mm isotropic
    resampled = loader.resample_to_isotropic(voxel_size=1.0)
    print(f"Resampled shape: {resampled.shape}")


# ─────────────────────────────────────────────────────────────────────────────
# LEARNING CHECKLIST
# ─────────────────────────────────────────────────────────────────────────────

"""
BEFORE YOU ADAPT THIS CODE:

□ Understand NIfTI file format (.nii, .nii.gz)
□ Know what affine matrix represents (spatial coordinates)
□ Understand orientation codes (LPI, RAS, etc.)
□ Know how to extract voxel spacing from affine
□ Understand why RAS orientation matters
□ Know how to normalize intensity
□ Know how to resample volumes
□ Understand converting to vtkImageData

MAGIC VIEWER INTEGRATION:

□ Use NiFTILoader in loader.py
□ Always reorient to RAS for consistency
□ Extract and display metadata
□ Handle compressed files (.nii.gz)
□ Show loading progress
□ Support optional resampling
□ Store original affine for export

TIPS:

✓ Always reorient to RAS for consistency
✓ Normalize intensity for better visualization
✓ Handle very large files with care
✓ Cache metadata for performance
✓ Support compressed (.nii.gz) files
✓ Preserve original affine for export

COMMON ISSUES:

✗ Not reorienting → Axes appear flipped
✗ Wrong voxel spacing → Measurements incorrect
✗ Not normalizing → Image too bright or dark
✗ Wrong axis order → Rotated incorrectly in 3D
"""

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("NIfTI VOLUME LOADER - REFERENCE")
    print("=" * 50)
    print("\nThis is a reference implementation.")
    print("Study the code patterns for robust NIfTI handling.")
    print("=" * 50 + "\n")
