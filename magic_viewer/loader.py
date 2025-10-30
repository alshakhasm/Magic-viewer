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
            print(f"Error loading DICOM: {e}")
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

        if ext == ".dcm":
            return FileLoader.load_dicom(filepath)
        elif ext == ".nrrd":
            return FileLoader.load_nrrd(filepath)
        elif ext in [".nii", ".gz"]:
            return FileLoader.load_nifti(filepath)
        else:
            print(f"Unsupported format: {ext}")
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
