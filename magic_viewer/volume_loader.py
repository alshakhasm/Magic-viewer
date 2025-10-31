"""
Volume Loader - Load complete DICOM series as 3D volumes
Groups DICOM files by series and stacks slices into 3D array
"""

import os
import numpy as np
import pydicom
from pathlib import Path


class VolumeLoader:
    """Load DICOM series as 3D volumes"""

    @staticmethod
    def load_dicom_series(folder_path):
        """
        Load all DICOM files in folder as a single 3D volume
        
        Args:
            folder_path: Path to folder containing DICOM series
            
        Returns:
            dict with keys:
                - volume: 3D numpy array (z, y, x)
                - series_info: dict with SeriesInstanceUID, PatientName, etc
                - slice_positions: z-coordinates of each slice
        """
        dicom_files = []
        
        # Find all DICOM files in folder
        for filename in os.listdir(folder_path):
            filepath = os.path.join(folder_path, filename)
            if os.path.isfile(filepath):
                if VolumeLoader._is_dicom(filepath):
                    dicom_files.append(filepath)
        
        if not dicom_files:
            return None
        
        print(f"📂 Found {len(dicom_files)} DICOM files in series")
        
        # Load and group by series
        series_data = VolumeLoader._group_by_series(dicom_files)
        
        if not series_data:
            return None
        
        # Use first (or only) series found
        series_uid = list(series_data.keys())[0]
        slices = series_data[series_uid]
        
        print(f"📊 Series UID: {series_uid}")
        print(f"📸 Loading {len(slices)} slices...")
        
        # Sort slices by position
        VolumeLoader._sort_slices(slices)
        
        # Stack into 3D volume
        volume_data = VolumeLoader._stack_slices(slices)
        
        if volume_data is None:
            return None
        
        # Get series info from first slice
        first_dcm = slices[0]['dcm']
        series_info = {
            'SeriesInstanceUID': series_uid,
            'PatientName': getattr(first_dcm, 'PatientName', 'Unknown'),
            'PatientID': getattr(first_dcm, 'PatientID', 'Unknown'),
            'Modality': getattr(first_dcm, 'Modality', 'Unknown'),
            'SeriesDescription': getattr(first_dcm, 'SeriesDescription', 'Unknown'),
            'SeriesNumber': getattr(first_dcm, 'SeriesNumber', 0),
            'NumSlices': len(slices),
        }
        
        print(f"✅ Volume loaded: {volume_data.shape}")
        print(f"   Patient: {series_info['PatientName']}")
        print(f"   Modality: {series_info['Modality']}")
        print(f"   Slices: {series_info['NumSlices']}")
        
        return {
            'volume': volume_data,
            'series_info': series_info,
            'slice_positions': [s['position'] for s in slices],
        }

    @staticmethod
    def _is_dicom(filepath):
        """Check if file is DICOM"""
        try:
            with open(filepath, 'rb') as f:
                f.seek(128)
                if f.read(4) == b'DICM':
                    return True
        except:
            pass
        return False

    @staticmethod
    def _group_by_series(dicom_files):
        """Group DICOM files by SeriesInstanceUID"""
        series_dict = {}
        
        for filepath in dicom_files:
            try:
                dcm = pydicom.dcmread(filepath, stop_before_pixels=True)
                series_uid = getattr(dcm, 'SeriesInstanceUID', 'Unknown')
                
                if series_uid not in series_dict:
                    series_dict[series_uid] = []
                
                series_dict[series_uid].append({
                    'filepath': filepath,
                    'dcm': dcm,
                    'position': None,
                })
            except Exception as e:
                print(f"⚠️ Failed to read {os.path.basename(filepath)}: {str(e)[:50]}")
        
        return series_dict

    @staticmethod
    def _sort_slices(slices):
        """
        Sort slices by z-position (ImagePositionPatient)
        Modifies slices in-place
        """
        def get_z_position(slice_info):
            dcm = slice_info['dcm']
            try:
                pos = dcm.ImagePositionPatient
                z = float(pos[2])  # Z coordinate
                slice_info['position'] = z
                return z
            except:
                return 0
        
        slices.sort(key=get_z_position)
        print(f"✅ Sorted {len(slices)} slices by position")

    @staticmethod
    def _stack_slices(slices):
        """
        Stack 2D slices into 3D volume
        Returns array with shape (z, y, x)
        """
        if not slices:
            return None
        
        # Read first slice to get dimensions
        try:
            first_dcm = pydicom.dcmread(slices[0]['filepath'])
            pixel_array = first_dcm.pixel_array
            
            if pixel_array is None:
                print("❌ Could not read pixel data from first slice")
                return None
            
            height, width = pixel_array.shape
            num_slices = len(slices)
            
            # Create 3D array
            volume = np.zeros((num_slices, height, width), dtype=pixel_array.dtype)
            
            # Fill volume with slices
            for i, slice_info in enumerate(slices):
                try:
                    dcm = pydicom.dcmread(slice_info['filepath'])
                    volume[i] = dcm.pixel_array
                except Exception as e:
                    print(f"⚠️ Failed to load slice {i}: {str(e)[:40]}")
                    # Leave as zeros
            
            print(f"✅ Created 3D volume: {volume.shape}, dtype: {volume.dtype}")
            print(f"   Value range: [{volume.min()}, {volume.max()}]")
            
            return volume
            
        except Exception as e:
            print(f"❌ Error stacking slices: {str(e)}")
            return None

    @staticmethod
    def load_volume_from_series_folder(folder_path):
        """
        Load DICOM series from folder
        
        Returns:
            Tuple (volume_3d, series_info, slice_positions)
        """
        result = VolumeLoader.load_dicom_series(folder_path)
        
        if result is None:
            return None, None, None
        
        return (
            result['volume'],
            result['series_info'],
            result['slice_positions']
        )
