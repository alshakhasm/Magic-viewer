"""
DICOM File Loader - Reference Implementation
═══════════════════════════════════════════════════════════════════════════════

Professional DICOM loading with metadata extraction, series handling, and
proper error handling. Study this for robust medical image file handling.

SOURCE: Medical imaging best practices
PURPOSE: Learn proper DICOM handling for loader.py implementation
LICENSE: MIT (Free to use and modify)

═══════════════════════════════════════════════════════════════════════════════
"""

import os
import numpy as np
import pydicom
from pydicom.data import get_testdata_files
from typing import Dict, List, Tuple, Optional
import vtk
from vtk.util import numpy_support

# ─────────────────────────────────────────────────────────────────────────────
# PART 1: DICOM SERIES HANDLING
# ─────────────────────────────────────────────────────────────────────────────

class DICOMSeriesHandler:
    """
    Handle loading DICOM series (multiple files forming one volume).
    
    LEARNING POINTS:
    • DICOM files are individual slices
    • Multiple files = single volume
    • Must sort by slice location
    • Must handle missing/corrupted files
    """
    
    def __init__(self, directory_path: str):
        """
        Initialize with directory containing DICOM files.
        
        Args:
            directory_path: Path to folder with DICOM files
        """
        self.directory = directory_path
        self.dicom_files = []
        self.series_info = {}
        self._scan_directory()
    
    def _scan_directory(self):
        """Scan directory for DICOM files."""
        for filename in os.listdir(self.directory):
            filepath = os.path.join(self.directory, filename)
            if self._is_dicom_file(filepath):
                self.dicom_files.append(filepath)
        
        if not self.dicom_files:
            raise ValueError(f"No DICOM files found in {self.directory}")
        
        print(f"Found {len(self.dicom_files)} DICOM files")
    
    def _is_dicom_file(self, filepath: str) -> bool:
        """Check if file is DICOM without full parsing."""
        try:
            # DICOM files start with 128 byte preamble + 'DICM'
            with open(filepath, 'rb') as f:
                f.seek(128)
                return f.read(4) == b'DICM'
        except:
            return False
    
    def get_series_info(self) -> Dict:
        """Extract metadata from first DICOM file."""
        first_file = self.dicom_files[0]
        ds = pydicom.dcmread(first_file, stop_before_pixels=True)
        
        return {
            'patient_name': str(ds.PatientName) if 'PatientName' in ds else 'Unknown',
            'patient_id': str(ds.PatientID) if 'PatientID' in ds else 'Unknown',
            'study_date': str(ds.StudyDate) if 'StudyDate' in ds else 'Unknown',
            'modality': str(ds.Modality) if 'Modality' in ds else 'Unknown',
            'series_description': str(ds.SeriesDescription) if 'SeriesDescription' in ds else 'Unknown',
            'number_of_frames': len(self.dicom_files),
            'slice_thickness': float(ds.SliceThickness) if 'SliceThickness' in ds else 1.0,
            'pixel_spacing': self._get_pixel_spacing(ds),
        }
    
    def _get_pixel_spacing(self, dicom_dataset) -> Tuple[float, float]:
        """Extract pixel spacing (mm per pixel)."""
        if 'PixelSpacing' in dicom_dataset:
            spacing = dicom_dataset.PixelSpacing
            return float(spacing[0]), float(spacing[1])
        return 1.0, 1.0
    
    def sort_by_slice_location(self) -> List[str]:
        """Sort files by slice location (Z position)."""
        slices = []
        
        for filepath in self.dicom_files:
            ds = pydicom.dcmread(filepath, stop_before_pixels=True)
            
            # Get slice location (Z position)
            if 'SliceLocation' in ds:
                slices.append((float(ds.SliceLocation), filepath))
            elif 'ImagePositionPatient' in ds:
                slices.append((float(ds.ImagePositionPatient[2]), filepath))
            else:
                slices.append((0, filepath))
        
        # Sort by Z position
        slices.sort(key=lambda x: x[0])
        
        sorted_files = [f for _, f in slices]
        print(f"Sorted {len(sorted_files)} slices by location")
        return sorted_files
    
    def load_volume_as_numpy(self) -> np.ndarray:
        """Load all DICOM files into single 3D numpy array."""
        sorted_files = self.sort_by_slice_location()
        
        # Load first slice to get dimensions
        first_ds = pydicom.dcmread(sorted_files[0])
        height, width = first_ds.pixel_array.shape
        num_slices = len(sorted_files)
        
        # Create 3D array
        volume = np.zeros((width, height, num_slices), dtype=np.int16)
        
        # Load all slices
        for i, filepath in enumerate(sorted_files):
            ds = pydicom.dcmread(filepath)
            pixel_array = ds.pixel_array
            
            # Apply DICOM window/level if present
            if 'WindowCenter' in ds and 'WindowWidth' in ds:
                pixel_array = self._apply_window_level(
                    pixel_array,
                    float(ds.WindowCenter),
                    float(ds.WindowWidth)
                )
            
            volume[:, :, i] = pixel_array
        
        print(f"Loaded volume: {volume.shape}, dtype: {volume.dtype}")
        return volume
    
    def _apply_window_level(self, pixel_array: np.ndarray, 
                           center: float, width: float) -> np.ndarray:
        """Apply DICOM window/level to pixel values."""
        lower = center - width / 2
        upper = center + width / 2
        
        windowed = np.clip(pixel_array, lower, upper)
        windowed = ((windowed - lower) / (upper - lower) * 255).astype(np.uint8)
        return windowed
    
    def load_volume_as_vtk_image(self) -> vtk.vtkImageData:
        """Load DICOM series as vtkImageData."""
        volume_array = self.load_volume_as_numpy()
        
        # Create vtkImageData
        vtk_volume = vtk.vtkImageData()
        vtk_volume.SetDimensions(volume_array.shape[0], 
                                 volume_array.shape[1], 
                                 volume_array.shape[2])
        
        # Convert numpy to VTK
        vtk_array = numpy_support.numpy_to_vtk(volume_array.ravel())
        vtk_array.SetNumberOfComponents(1)
        
        vtk_volume.GetPointData().SetScalars(vtk_array)
        
        # Set spacing (pixel size in mm)
        series_info = self.get_series_info()
        px_spacing, py_spacing = series_info['pixel_spacing']
        slice_thickness = series_info['slice_thickness']
        
        vtk_volume.SetSpacing(px_spacing, py_spacing, slice_thickness)
        
        print(f"Created vtkImageData: {vtk_volume.GetDimensions()}, "
              f"spacing: {vtk_volume.GetSpacing()}")
        return vtk_volume


# ─────────────────────────────────────────────────────────────────────────────
# PART 2: METADATA EXTRACTION
# ─────────────────────────────────────────────────────────────────────────────

class DICOMMetadataExtractor:
    """
    Extract comprehensive metadata from DICOM files.
    
    LEARNING POINTS:
    • Patient information
    • Study information
    • Image geometry
    • Acquisition parameters
    • Important for medical apps
    """
    
    def __init__(self, filepath: str):
        """Load DICOM file."""
        self.filepath = filepath
        self.ds = pydicom.dcmread(filepath)
    
    def get_patient_info(self) -> Dict:
        """Extract patient demographic information."""
        return {
            'name': str(self.ds.PatientName) if 'PatientName' in self.ds else 'N/A',
            'id': str(self.ds.PatientID) if 'PatientID' in self.ds else 'N/A',
            'age': str(self.ds.PatientAge) if 'PatientAge' in self.ds else 'N/A',
            'sex': str(self.ds.PatientSex) if 'PatientSex' in self.ds else 'N/A',
            'birth_date': str(self.ds.PatientBirthDate) if 'PatientBirthDate' in self.ds else 'N/A',
        }
    
    def get_study_info(self) -> Dict:
        """Extract study information."""
        return {
            'study_id': str(self.ds.StudyID) if 'StudyID' in self.ds else 'N/A',
            'study_date': str(self.ds.StudyDate) if 'StudyDate' in self.ds else 'N/A',
            'study_time': str(self.ds.StudyTime) if 'StudyTime' in self.ds else 'N/A',
            'study_description': str(self.ds.StudyDescription) if 'StudyDescription' in self.ds else 'N/A',
            'institution': str(self.ds.InstitutionName) if 'InstitutionName' in self.ds else 'N/A',
        }
    
    def get_image_geometry(self) -> Dict:
        """Extract image spatial information."""
        return {
            'width': int(self.ds.Columns) if 'Columns' in self.ds else 0,
            'height': int(self.ds.Rows) if 'Rows' in self.ds else 0,
            'pixel_spacing': self._get_pixel_spacing(),
            'slice_location': float(self.ds.SliceLocation) if 'SliceLocation' in self.ds else 0,
            'image_position': self._get_image_position(),
            'image_orientation': self._get_image_orientation(),
        }
    
    def _get_pixel_spacing(self) -> Tuple[float, float]:
        """Extract pixel spacing in mm."""
        if 'PixelSpacing' in self.ds:
            spacing = self.ds.PixelSpacing
            return float(spacing[0]), float(spacing[1])
        return 1.0, 1.0
    
    def _get_image_position(self) -> List[float]:
        """Extract patient position at image origin."""
        if 'ImagePositionPatient' in self.ds:
            pos = self.ds.ImagePositionPatient
            return [float(p) for p in pos]
        return [0, 0, 0]
    
    def _get_image_orientation(self) -> List[List[float]]:
        """Extract image orientation matrix."""
        if 'ImageOrientationPatient' in self.ds:
            ori = self.ds.ImageOrientationPatient
            x_axis = [float(ori[0]), float(ori[1]), float(ori[2])]
            y_axis = [float(ori[3]), float(ori[4]), float(ori[5])]
            return [x_axis, y_axis]
        return [[1, 0, 0], [0, 1, 0]]
    
    def get_acquisition_parameters(self) -> Dict:
        """Extract acquisition parameters."""
        return {
            'modality': str(self.ds.Modality) if 'Modality' in self.ds else 'N/A',
            'bits_allocated': int(self.ds.BitsAllocated) if 'BitsAllocated' in self.ds else 0,
            'bits_stored': int(self.ds.BitsStored) if 'BitsStored' in self.ds else 0,
            'high_bit': int(self.ds.HighBit) if 'HighBit' in self.ds else 0,
            'pixel_representation': int(self.ds.PixelRepresentation) if 'PixelRepresentation' in self.ds else 0,
            'rescale_intercept': float(self.ds.RescaleIntercept) if 'RescaleIntercept' in self.ds else 0,
            'rescale_slope': float(self.ds.RescaleSlope) if 'RescaleSlope' in self.ds else 1,
        }
    
    def get_all_metadata(self) -> Dict:
        """Get comprehensive metadata report."""
        return {
            'patient': self.get_patient_info(),
            'study': self.get_study_info(),
            'geometry': self.get_image_geometry(),
            'acquisition': self.get_acquisition_parameters(),
        }


# ─────────────────────────────────────────────────────────────────────────────
# PART 3: ERROR HANDLING AND VALIDATION
# ─────────────────────────────────────────────────────────────────────────────

class DICOMValidator:
    """
    Validate DICOM files for integrity and consistency.
    
    LEARNING POINTS:
    • Check for required tags
    • Verify geometric consistency
    • Detect corrupted files
    • Provide helpful error messages
    """
    
    @staticmethod
    def validate_file(filepath: str) -> Tuple[bool, str]:
        """
        Validate single DICOM file.
        
        Returns:
            (is_valid, message)
        """
        try:
            # Check file exists
            if not os.path.exists(filepath):
                return False, f"File not found: {filepath}"
            
            # Check if DICOM
            if not DICOMValidator._is_dicom(filepath):
                return False, f"Not a valid DICOM file: {filepath}"
            
            # Load and check required tags
            ds = pydicom.dcmread(filepath, stop_before_pixels=True)
            
            required_tags = ['PatientName', 'PatientID', 'StudyDate', 'Modality']
            missing = [tag for tag in required_tags if tag not in ds]
            
            if missing:
                return False, f"Missing required tags: {missing}"
            
            # Check image data
            if 'Rows' not in ds or 'Columns' not in ds:
                return False, "Missing image dimensions"
            
            return True, "Valid DICOM file"
        
        except Exception as e:
            return False, f"Error validating file: {str(e)}"
    
    @staticmethod
    def validate_series(directory: str) -> Tuple[bool, List[str], List[str]]:
        """
        Validate all DICOM files in directory.
        
        Returns:
            (is_valid_series, valid_files, error_messages)
        """
        valid_files = []
        errors = []
        
        for filename in os.listdir(directory):
            filepath = os.path.join(directory, filename)
            is_valid, message = DICOMValidator.validate_file(filepath)
            
            if is_valid:
                valid_files.append(filepath)
            else:
                errors.append(f"{filename}: {message}")
        
        series_valid = len(valid_files) > 0 and len(errors) == 0
        return series_valid, valid_files, errors
    
    @staticmethod
    def _is_dicom(filepath: str) -> bool:
        """Check DICOM magic number."""
        try:
            with open(filepath, 'rb') as f:
                f.seek(128)
                return f.read(4) == b'DICM'
        except:
            return False


# ─────────────────────────────────────────────────────────────────────────────
# PART 4: MINIMAL EXAMPLE
# ─────────────────────────────────────────────────────────────────────────────

def example_load_dicom_series():
    """Example: Load DICOM series from directory."""
    print("\nExample: Load DICOM Series")
    print("─" * 50)
    
    # Specify directory with DICOM files
    dicom_dir = "/path/to/dicom/directory"
    
    # Validate first
    is_valid, valid_files, errors = DICOMValidator.validate_series(dicom_dir)
    
    if not is_valid:
        print(f"Validation errors:")
        for error in errors:
            print(f"  {error}")
        return
    
    print(f"Found {len(valid_files)} valid DICOM files")
    
    # Load series
    handler = DICOMSeriesHandler(dicom_dir)
    series_info = handler.get_series_info()
    
    print(f"Patient: {series_info['patient_name']}")
    print(f"Modality: {series_info['modality']}")
    print(f"Frames: {series_info['number_of_frames']}")
    print(f"Slice thickness: {series_info['slice_thickness']} mm")
    
    # Load as VTK
    vtk_volume = handler.load_volume_as_vtk_image()
    print(f"Volume loaded: {vtk_volume.GetDimensions()}")


def example_extract_metadata():
    """Example: Extract metadata from single file."""
    print("\nExample: Extract Metadata")
    print("─" * 50)
    
    # Load single DICOM file
    dicom_file = "/path/to/dicom/file.dcm"
    
    extractor = DICOMMetadataExtractor(dicom_file)
    metadata = extractor.get_all_metadata()
    
    print("Patient Info:")
    for key, value in metadata['patient'].items():
        print(f"  {key}: {value}")
    
    print("\nStudy Info:")
    for key, value in metadata['study'].items():
        print(f"  {key}: {value}")


# ─────────────────────────────────────────────────────────────────────────────
# LEARNING CHECKLIST
# ─────────────────────────────────────────────────────────────────────────────

"""
BEFORE YOU ADAPT THIS CODE:

□ Understand DICOM file format basics
□ Know DICOM series = multiple files with one patient data
□ Know DICOM tags and how to access them
□ Understand pixel spacing and slice location
□ Know how to handle missing/corrupted files
□ Understand Window/Level concept in DICOM
□ Know how to convert DICOM to numpy array
□ Know how to create vtkImageData

MAGIC VIEWER INTEGRATION:

□ Use DICOMSeriesHandler in loader.py
□ Use DICOMValidator to check files
□ Extract metadata for display
□ Handle errors gracefully
□ Show loading progress for large series
□ Store metadata in session

TIPS:

✓ Always validate files before loading
✓ Sort by slice location for correct order
✓ Handle different DICOM variations
✓ Show loading progress for large datasets
✓ Cache metadata for performance
✓ Support compressed DICOM files

COMMON ISSUES:

✗ Files not sorted correctly → Corrupted 3D volume
✗ Missing Window/Level → Raw pixel values not useful
✗ Not handling big endian → Values incorrect
✗ Not extracting metadata → Can't show patient info
"""

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("DICOM FILE LOADER - REFERENCE")
    print("=" * 50)
    print("\nThis is a reference implementation.")
    print("Study the code patterns for robust DICOM handling.")
    print("=" * 50 + "\n")
