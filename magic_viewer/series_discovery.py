"""
Series Discovery - Auto-discover and parse DICOM series from folders
Mimics how 3D Slicer automatically discovers and groups DICOM series
"""

import os
import hashlib
import pydicom
from pathlib import Path
from collections import defaultdict


class SeriesDiscovery:
    """
    Automatically discover DICOM series in a folder.
    
    Like 3D Slicer:
    1. Scan folder recursively for all DICOM files
    2. Group by SeriesInstanceUID 
    3. Filter out incomplete series
    4. Return organized list of loadable series
    """
    
    @staticmethod
    def scan_folder_for_series(folder_path, recursive=True, max_depth=None):
        """
        Scan folder and auto-discover DICOM series.
        
        Args:
            folder_path: Root folder to scan
            recursive: Whether to scan subdirectories
            max_depth: Maximum recursion depth (None = unlimited)
            
        Returns:
            List of dicts, each representing a complete DICOM series:
            [
                {
                    'series_uid': 'x.y.z.uid',
                    'series_number': 1,
                    'series_description': 'BRAIN T2',
                    'patient_name': 'John Doe',
                    'patient_id': 'ID123',
                    'modality': 'MR',
                    'num_files': 45,
                    'folder_path': '/path/to/series',
                    'dicom_files': ['/path/file1.dcm', ...]  # List of file paths
                },
                ...
            ]
        """
        print(f"🔍 Scanning for DICOM series in: {folder_path}")
        
        # Step 1: Find all DICOM files
        dicom_files = SeriesDiscovery._find_dicom_files(
            folder_path, 
            recursive=recursive,
            max_depth=max_depth
        )
        
        if not dicom_files:
            print("⚠️  No DICOM files found")
            return []
        
        print(f"📂 Found {len(dicom_files)} DICOM files")
        
        # Step 2: Group by series
        series_dict = SeriesDiscovery._group_by_series(dicom_files)
        
        if not series_dict:
            print("⚠️  No valid series found")
            return []
        
        print(f"📊 Found {len(series_dict)} series")
        
        # Step 3: Build series info list (sorted by series number)
        series_list = []
        for series_uid, files_info in series_dict.items():
            # Accept series with any number of files (even single files like scouts/localizers)
            # Only skip empty series
            if len(files_info) < 1:
                print(f"⏭️  Skipping empty series {series_uid[:8]}...")
                continue
            
            # Get metadata from first file
            first_file_info = files_info[0]
            series_num = first_file_info.get('SeriesNumber', 0)
            
            series_info = {
                'series_uid': series_uid,
                'series_number': series_num,
                'series_description': first_file_info.get('SeriesDescription', 'Unknown'),
                'patient_name': first_file_info.get('PatientName', 'Unknown'),
                'patient_id': first_file_info.get('PatientID', 'Unknown'),
                'modality': first_file_info.get('Modality', 'Unknown'),
                'num_files': len(files_info),
                'folder_path': folder_path,
                'dicom_files': [f['filepath'] for f in files_info],
            }
            
            series_list.append(series_info)
        
        # Sort by series number
        series_list.sort(key=lambda x: x['series_number'])
        
        print(f"✅ Discovered {len(series_list)} complete series")
        for i, s in enumerate(series_list, 1):
            print(f"   {i}. {s['series_description']} ({s['modality']}) - {s['num_files']} files")
        
        return series_list
    
    @staticmethod
    def _find_dicom_files(folder_path, recursive=True, max_depth=None, current_depth=0):
        """
        Find all DICOM files in folder.
        
        Returns:
            List of file paths that are valid DICOM files
        """
        dicom_files = []
        
        # Check recursion depth
        if max_depth is not None and current_depth >= max_depth:
            return dicom_files
        
        try:
            items = os.listdir(folder_path)
        except PermissionError:
            print(f"⚠️  Permission denied: {folder_path}")
            return dicom_files
        
        for item in items:
            item_path = os.path.join(folder_path, item)
            
            if os.path.isfile(item_path):
                # Check if it's a DICOM file
                if SeriesDiscovery._is_dicom(item_path):
                    dicom_files.append(item_path)
            
            elif os.path.isdir(item_path) and recursive:
                # Recurse into subdirectory
                dicom_files.extend(
                    SeriesDiscovery._find_dicom_files(
                        item_path,
                        recursive=True,
                        max_depth=max_depth,
                        current_depth=current_depth + 1
                    )
                )
        
        return dicom_files
    
    @staticmethod
    def _is_dicom(filepath):
        """Check if file is valid DICOM"""
        try:
            # Prefer an actual DICOM read – this succeeds even without Part 10 headers.
            pydicom.dcmread(filepath, stop_before_pixels=True, force=True)
            return True
        except (IsADirectoryError, FileNotFoundError, PermissionError):
            return False
        except Exception:
            # Fallback to magic-byte detection if the read fails.
            pass

        try:
            with open(filepath, 'rb') as f:
                f.seek(128)
                magic = f.read(4)
                return magic == b'DICM'
        except Exception:
            return False
    
    @staticmethod
    def _group_by_series(dicom_files):
        """
        Group DICOM files by SeriesInstanceUID.
        
        Returns:
            Dict: {series_uid: [file_info, ...]}
        """
        series_dict = defaultdict(list)
        
        for filepath in dicom_files:
            try:
                # Read DICOM header (without pixel data for speed)
                dcm = pydicom.dcmread(filepath, stop_before_pixels=True)
                
                series_uid = getattr(dcm, 'SeriesInstanceUID', None)
                fallback_uid = False
                
                if not series_uid:
                    # Use StudyInstanceUID or folder-based fallback so we don't drop valid series
                    study_uid = getattr(dcm, 'StudyInstanceUID', None)
                    if study_uid:
                        series_uid = f"{study_uid}_fallback"
                    else:
                        # Build deterministic UID from folder path
                        folder_uid = Path(filepath).parent.as_posix()
                        hashed_folder = hashlib.sha1(folder_uid.encode('utf-8')).hexdigest()
                        series_uid = f"fallback_{hashed_folder}"
                    fallback_uid = True
                    print(f"⚠️  No SeriesInstanceUID in {os.path.basename(filepath)} - using fallback UID")
                
                # Extract key metadata
                file_info = {
                    'filepath': filepath,
                    'SeriesInstanceUID': series_uid,
                    'SeriesNumber': int(getattr(dcm, 'SeriesNumber', 0) or 0),
                    'SeriesDescription': getattr(dcm, 'SeriesDescription', 'Unknown'),
                    'PatientName': str(getattr(dcm, 'PatientName', 'Unknown')),
                    'PatientID': getattr(dcm, 'PatientID', 'Unknown'),
                    'Modality': getattr(dcm, 'Modality', 'Unknown'),
                    'InstanceNumber': int(getattr(dcm, 'InstanceNumber', 0) or 0),
                    'ImagePositionPatient': getattr(dcm, 'ImagePositionPatient', None),
                    'FallbackSeriesUID': fallback_uid,
                }
                
                series_dict[series_uid].append(file_info)
                
            except Exception as e:
                print(f"⚠️  Failed to read {os.path.basename(filepath)}: {str(e)[:50]}")
        
        return dict(series_dict)
    
    @staticmethod
    def get_series_file_list(series_info):
        """
        Get ordered list of DICOM files for a series.
        Sorts by ImagePositionPatient (z-coordinate).
        
        Args:
            series_info: Series info dict from scan_folder_for_series()
            
        Returns:
            Sorted list of file paths
        """
        dicom_files = series_info['dicom_files']
        
        # Read metadata and sort by z position
        file_metadata = []
        for filepath in dicom_files:
            try:
                dcm = pydicom.dcmread(filepath, stop_before_pixels=True)
                pos = getattr(dcm, 'ImagePositionPatient', None)
                z_pos = float(pos[2]) if pos else 0
                file_metadata.append((filepath, z_pos))
            except:
                file_metadata.append((filepath, 0))
        
        # Sort by z position
        file_metadata.sort(key=lambda x: x[1])
        
        return [fp for fp, _ in file_metadata]
