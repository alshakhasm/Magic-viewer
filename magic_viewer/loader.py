"""
File loading for supported formats
Supported: DICOM (.dcm), NRRD (.nrrd), NIfTI (.nii, .nii.gz), STL (.stl), VTK (.vtk), SEG.NRRD (.seg.nrrd)
"""

import os
import pydicom
import nrrd
import nibabel as nib


class FileLoader:
    """Load various surgical imaging file formats"""

    SUPPORTED_VOLUMES = [".dcm", ".nrrd", ".nii", ".nii.gz"]
    SUPPORTED_SEGMENTATIONS = [".stl", ".vtk", ".seg.nrrd"]

    @staticmethod
    def load_dicom(filepath):
        """Load DICOM file"""
        try:
            dcm = pydicom.dcmread(filepath)
            return dcm.pixel_array
        except Exception as e:
            print(f"Error loading DICOM: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return None

    @staticmethod
    def load_nrrd(filepath):
        """Load NRRD file"""
        try:
            data, header = nrrd.read(filepath)
            return data
        except Exception as e:
            print(f"Error loading NRRD: {e}")
            return None

    @staticmethod
    def load_nifti(filepath):
        """Load NIfTI file (.nii or .nii.gz)"""
        try:
            img = nib.load(filepath)
            return img.get_fdata()
        except Exception as e:
            print(f"Error loading NIfTI: {e}")
            return None

    @staticmethod
    def load_stl(filepath):
        """Load STL file"""
        try:
            import pyvista as pv

            mesh = pv.read(filepath)
            return mesh
        except Exception as e:
            print(f"Error loading STL: {e}")
            return None

    @staticmethod
    def load_volume(filepath):
        """Automatically detect and load volume file"""
        _, ext = os.path.splitext(filepath)
        ext = ext.lower()

        # Try by standard extension first
        if ext == ".dcm":
            return FileLoader.load_dicom(filepath)
        elif ext == ".nrrd":
            return FileLoader.load_nrrd(filepath)
        elif ext in [".nii", ".gz"]:
            return FileLoader.load_nifti(filepath)
        
        # For non-standard extensions or no extension, try magic byte detection
        # Try DICOM first (magic bytes: DICM at offset 128)
        try:
            with open(filepath, 'rb') as f:
                f.seek(128)
                magic = f.read(4)
                if magic == b'DICM':
                    print(f"Detected DICOM by magic bytes (file: {os.path.basename(filepath)})")
                    return FileLoader.load_dicom(filepath)
        except Exception as e:
            print(f"DICOM magic byte check failed: {e}")
        
        # Try NIfTI
        try:
            print(f"Attempting to load as NIfTI...")
            result = FileLoader.load_nifti(filepath)
            if result is not None:
                print(f"Successfully loaded as NIfTI")
                return result
        except Exception as e:
            print(f"NIfTI load failed: {type(e).__name__}")
        
        # Try NRRD
        try:
            print(f"Attempting to load as NRRD...")
            result = FileLoader.load_nrrd(filepath)
            if result is not None:
                print(f"Successfully loaded as NRRD")
                return result
        except Exception as e:
            print(f"NRRD load failed: {type(e).__name__}")
        
        print(f"Unsupported format: {ext} (file: {os.path.basename(filepath)})")
        return None

    @staticmethod
    def load_segmentation(filepath):
        """Automatically detect and load segmentation file"""
        _, ext = os.path.splitext(filepath)
        ext = ext.lower()

        if ext == ".stl":
            return FileLoader.load_stl(filepath)
        elif ext == ".vtk":
            return FileLoader.load_stl(filepath)  # PyVista handles VTK
        else:
            print(f"Unsupported segmentation format: {ext}")
            return None
