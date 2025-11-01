"""
Volume Loader - Load complete DICOM series as 3D volumes
Groups DICOM files by series and stacks slices into 3D array
"""

import os
import numpy as np
import pydicom
from pathlib import Path
from .series_discovery import SeriesDiscovery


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
            'StudyInstanceUID': getattr(first_dcm, 'StudyInstanceUID', 'Unknown'),
            'StudyID': getattr(first_dcm, 'StudyID', 'Unknown'),
            'StudyDescription': getattr(first_dcm, 'StudyDescription', 'Unknown'),
            'PatientName': getattr(first_dcm, 'PatientName', 'Unknown'),
            'PatientID': getattr(first_dcm, 'PatientID', 'Unknown'),
            'PatientBirthDate': getattr(first_dcm, 'PatientBirthDate', 'Unknown'),
            'Modality': getattr(first_dcm, 'Modality', 'Unknown'),
            'SeriesDescription': getattr(first_dcm, 'SeriesDescription', 'Unknown'),
            'SeriesNumber': getattr(first_dcm, 'SeriesNumber', 0),
            'StudyDate': getattr(first_dcm, 'StudyDate', 'Unknown'),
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
            # Attempt a lightweight DICOM read first – handles files without
            # the optional Part 10 header.
            pydicom.dcmread(filepath, stop_before_pixels=True, force=True)
            return True
        except (IsADirectoryError, FileNotFoundError, PermissionError):
            return False
        except Exception:
            # Fallback to legacy magic-byte probe below.
            pass

        try:
            with open(filepath, 'rb') as f:
                f.seek(128)
                if f.read(4) == b'DICM':
                    return True
        except Exception:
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
    
    @staticmethod
    def auto_discover_and_load_series(folder_path):
        """
        Auto-discover all DICOM series in folder and load them.
        Like 3D Slicer - automatically finds and stacks all series.
        
        Args:
            folder_path: Root folder to scan
            
        Returns:
            List of loaded volumes:
            [
                {
                    'series_uid': 'uid',
                    'series_info': {...},
                    'volume': numpy_array,
                    'slice_positions': [...],
                    'series_description': 'BRAIN T2',
                },
                ...
            ]
        """
        print(f"\n🔍 Auto-discovering DICOM series in: {folder_path}")
        
        # Step 1: Discover all series
        discovered_series = SeriesDiscovery.scan_folder_for_series(folder_path)
        
        if not discovered_series:
            print("❌ No valid DICOM series found")
            return []
        
        # Step 2: Load each series
        loaded_volumes = []
        for series_info in discovered_series:
            try:
                print(f"\n📊 Loading: {series_info['series_description']} ({series_info['modality']})")
                volume = VolumeLoader.load_dicom_series_from_files(
                    series_info['dicom_files']
                )
                
                if volume is not None and volume['volume'] is not None:
                    loaded_volumes.append({
                        'series_uid': series_info['series_uid'],
                        'series_info': volume['series_info'],
                        'volume': volume['volume'],
                        'slice_positions': volume['slice_positions'],
                        'series_description': series_info['series_description'],
                        'patient_name': series_info['patient_name'],
                        'modality': series_info['modality'],
                        'num_files': series_info['num_files'],
                    })
                    print(f"✅ Loaded successfully: {volume['volume'].shape}")
            except Exception as e:
                print(f"❌ Failed to load series: {str(e)[:100]}")
        
        print(f"\n✅ Total loaded volumes: {len(loaded_volumes)}")
        return loaded_volumes
    
    @staticmethod
    def load_dicom_series_from_files(dicom_files):
        """
        Load DICOM series from list of file paths.
        
        Args:
            dicom_files: List of DICOM file paths
            
        Returns:
            dict with volume, series_info, slice_positions
        """
        if not dicom_files:
            return None
        
        print(f"📸 Loading {len(dicom_files)} DICOM files...")
        
        # Sort files by z position
        files_with_pos = []
        for filepath in dicom_files:
            try:
                dcm = pydicom.dcmread(filepath, stop_before_pixels=True)
                pos = getattr(dcm, 'ImagePositionPatient', None)
                z_pos = float(pos[2]) if pos else 0
                files_with_pos.append((filepath, z_pos, dcm))
            except Exception as e:
                print(f"⚠️  Failed to read header {os.path.basename(filepath)}: {str(e)[:40]}")
        
        if not files_with_pos:
            return None
        
        # Sort by z position
        files_with_pos.sort(key=lambda x: x[1])
        dicom_files_sorted = [f[0] for f in files_with_pos]
        
        print(f"✅ Sorted {len(dicom_files_sorted)} files by position")
        
        # Stack into 3D volume
        volume_data = VolumeLoader._stack_slices_from_files(dicom_files_sorted)
        
        if volume_data is None:
            return None
        
        # Get series info from first file
        first_dcm = pydicom.dcmread(dicom_files_sorted[0], stop_before_pixels=True)
        series_uid = getattr(first_dcm, 'SeriesInstanceUID', 'Unknown')
        
        series_info = {
            'SeriesInstanceUID': series_uid,
            'StudyInstanceUID': getattr(first_dcm, 'StudyInstanceUID', 'Unknown'),
            'StudyID': getattr(first_dcm, 'StudyID', 'Unknown'),
            'StudyDescription': getattr(first_dcm, 'StudyDescription', 'Unknown'),
            'PatientName': str(getattr(first_dcm, 'PatientName', 'Unknown')),
            'PatientID': getattr(first_dcm, 'PatientID', 'Unknown'),
            'PatientBirthDate': getattr(first_dcm, 'PatientBirthDate', 'Unknown'),
            'Modality': getattr(first_dcm, 'Modality', 'Unknown'),
            'SeriesDescription': getattr(first_dcm, 'SeriesDescription', 'Unknown'),
            'SeriesNumber': int(getattr(first_dcm, 'SeriesNumber', 0) or 0),
            'StudyDate': getattr(first_dcm, 'StudyDate', 'Unknown'),
            'NumSlices': len(dicom_files_sorted),
        }
        
        print(f"✅ Loaded volume: {volume_data.shape}")
        
        return {
            'volume': volume_data,
            'series_info': series_info,
            'slice_positions': [f[1] for f in files_with_pos],
        }
    
    @staticmethod
    def _stack_slices_from_files(dicom_files):
        """
        Stack DICOM files into 3D volume.
        
        Args:
            dicom_files: List of file paths (already sorted)
            
        Returns:
            3D numpy array (z, y, x) or None if failed
        """
        if not dicom_files:
            return None
        
        try:
            # Read first slice to get dimensions
            first_dcm = pydicom.dcmread(dicom_files[0])
            pixel_array = first_dcm.pixel_array
            
            if pixel_array is None:
                print("❌ Could not read pixel data from first slice")
                return None
            
            height, width = pixel_array.shape
            num_slices = len(dicom_files)
            
            # Create 3D array
            volume = np.zeros((num_slices, height, width), dtype=pixel_array.dtype)
            
            # Fill volume with slices
            for i, filepath in enumerate(dicom_files):
                try:
                    dcm = pydicom.dcmread(filepath)
                    volume[i] = dcm.pixel_array
                except Exception as e:
                    print(f"⚠️  Failed to load slice {i}: {str(e)[:40]}")
                    # Leave as zeros
            
            print(f"✅ Created 3D volume: {volume.shape}")
            print(f"   Value range: [{volume.min()}, {volume.max()}]")
            
            return volume
            
        except Exception as e:
            print(f"❌ Error stacking slices: {str(e)}")
            return None
