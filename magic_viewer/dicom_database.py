"""
Persistent DICOM Database - Store and cache DICOM series locally
Mimics 3D Slicer's DICOM database structure

Database location is configurable via AppSettings (default: ~/Documents/MagicViewer_DICOM_DB)
"""

import os
import json
import shutil
from pathlib import Path
from datetime import datetime

# Import settings - but handle if not available (for testing)
try:
    from magic_viewer.app_settings import AppSettings
    HAS_SETTINGS = True
except ImportError:
    HAS_SETTINGS = False


class DICOMDatabase:
    """
    Persistent DICOM database for caching imported series.
    
    Structure:
    ~/.magic_viewer_dicom_database/
    ├── index.json              # Database metadata index
    └── series/
        ├── uid_1/
        │   ├── metadata.json
        │   ├── series_001.dcm
        │   ├── series_002.dcm
        │   └── ...
        ├── uid_2/
        │   ├── metadata.json
        │   ├── series_001.dcm
        │   └── ...
        └── ...
    """
    
    def __init__(self, db_path=None):
        """
        Initialize DICOM database.
        
        Args:
            db_path: Path to database folder (default: configured in AppSettings)
                    Falls back to ~/Documents/MagicViewer_DICOM_DB
        """
        if db_path is None:
            # Try to use configured path from AppSettings
            if HAS_SETTINGS:
                try:
                    self.db_path = AppSettings.get_instance().get_dicom_database_path()
                except Exception:
                    # Fallback if settings fails
                    self.db_path = Path.home() / "Documents" / "MagicViewer_DICOM_DB"
            else:
                # Fallback if AppSettings not available
                self.db_path = Path.home() / "Documents" / "MagicViewer_DICOM_DB"
        else:
            self.db_path = Path(db_path)
        
        self.series_path = self.db_path / "series"
        self.index_file = self.db_path / "index.json"
        
        # Create database structure if doesn't exist
        self._init_database()
    
    def _init_database(self):
        """Create database folder structure"""
        print(f"📦 Initializing DICOM database at: {self.db_path}")
        
        self.db_path.mkdir(parents=True, exist_ok=True)
        self.series_path.mkdir(parents=True, exist_ok=True)
        
        # Create index if doesn't exist
        if not self.index_file.exists():
            self._save_index({})
            print(f"✅ Created database index: {self.index_file}")
        
        print(f"✅ Database ready: {self.db_path}")
    
    def import_series(self, series_uid, dicom_files, series_info):
        """
        Import a DICOM series into the database.
        
        Args:
            series_uid: SeriesInstanceUID
            dicom_files: List of DICOM file paths to import
            series_info: Dict with series metadata (PatientName, Modality, etc.)
            
        Returns:
            Dict with imported series info and database location
        """
        print(f"\n📥 Importing series: {series_info.get('SeriesDescription', 'Unknown')}")
        
        # Create series folder in database
        series_db_path = self.series_path / series_uid
        series_db_path.mkdir(parents=True, exist_ok=True)
        
        # Copy DICOM files
        imported_files = []
        for i, src_file in enumerate(dicom_files, 1):
            try:
                filename = os.path.basename(src_file)
                dst_file = series_db_path / filename
                shutil.copy2(src_file, dst_file)
                imported_files.append(str(dst_file))
                print(f"  ✓ Copied file {i}/{len(dicom_files)}: {filename}")
            except Exception as e:
                print(f"  ⚠️  Failed to copy {src_file}: {e}")
        
        # Store metadata
        metadata = {
            'series_uid': series_uid,
            'series_description': series_info.get('SeriesDescription', 'Unknown'),
            'patient_name': str(series_info.get('PatientName', 'Unknown')),
            'patient_id': series_info.get('PatientID', 'Unknown'),
            'modality': series_info.get('Modality', 'Unknown'),
            'num_slices': series_info.get('NumSlices', 0),
            'volume_shape': str(series_info.get('VolumeShape', (0, 0, 0))),
            'imported_date': datetime.now().isoformat(),
            'imported_files': imported_files,
        }
        
        self._save_metadata(series_uid, metadata)
        
        # Update index
        self._add_to_index(series_uid, metadata)
        
        print(f"✅ Imported: {len(imported_files)} files to {series_db_path}")
        
        return {
            'series_uid': series_uid,
            'database_path': str(series_db_path),
            'imported_files': imported_files,
            'metadata': metadata,
        }
    
    def get_series_files(self, series_uid):
        """
        Get list of DICOM files for a series from database.
        
        Args:
            series_uid: SeriesInstanceUID
            
        Returns:
            List of DICOM file paths in database
        """
        series_db_path = self.series_path / series_uid
        
        if not series_db_path.exists():
            return None
        
        # Get all files except metadata.json
        dicom_files = sorted([
            str(f) for f in series_db_path.iterdir()
            if f.is_file() and f.name != "metadata.json"
        ])
        
        return dicom_files if dicom_files else None
    
    def get_series_metadata(self, series_uid):
        """
        Get metadata for a series.
        
        Args:
            series_uid: SeriesInstanceUID
            
        Returns:
            Dict with series metadata
        """
        metadata_file = self.series_path / series_uid / "metadata.json"
        
        if not metadata_file.exists():
            return None
        
        with open(metadata_file, 'r') as f:
            return json.load(f)
    
    def list_all_series(self):
        """
        List all series in database.
        
        Returns:
            List of series UIDs
        """
        if not self.series_path.exists():
            return []
        
        series_list = [
            d.name for d in self.series_path.iterdir()
            if d.is_dir() and (d / "metadata.json").exists()
        ]
        
        return sorted(series_list)
    
    def get_all_series_info(self):
        """
        Get metadata for all series in database.
        
        Returns:
            List of dicts with series metadata
        """
        series_list = []
        
        for series_uid in self.list_all_series():
            metadata = self.get_series_metadata(series_uid)
            if metadata:
                series_list.append(metadata)
        
        return series_list
    
    def remove_series(self, series_uid):
        """
        Remove a series from database.
        
        Args:
            series_uid: SeriesInstanceUID
            
        Returns:
            bool - True if removed successfully
        """
        series_db_path = self.series_path / series_uid
        
        if not series_db_path.exists():
            print(f"⚠️  Series not found: {series_uid}")
            return False
        
        try:
            shutil.rmtree(series_db_path)
            self._remove_from_index(series_uid)
            print(f"✅ Removed series from database: {series_uid[:20]}...")
            return True
        except Exception as e:
            print(f"❌ Failed to remove series: {e}")
            return False
    
    def clear_database(self):
        """Clear all series from database"""
        try:
            if self.series_path.exists():
                shutil.rmtree(self.series_path)
                self.series_path.mkdir(parents=True, exist_ok=True)
            
            self._save_index({})
            print(f"✅ Database cleared: {self.db_path}")
            return True
        except Exception as e:
            print(f"❌ Failed to clear database: {e}")
            return False
    
    def get_database_size(self):
        """Get total size of database in bytes"""
        total_size = 0
        
        if self.db_path.exists():
            for dirpath, dirnames, filenames in os.walk(self.db_path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    total_size += os.path.getsize(filepath)
        
        return total_size
    
    def get_database_stats(self):
        """Get database statistics"""
        series_list = self.list_all_series()
        all_files = 0
        
        for series_uid in series_list:
            series_db_path = self.series_path / series_uid
            all_files += len(list(series_db_path.glob("*.dcm")))
        
        db_size = self.get_database_size()
        
        return {
            'num_series': len(series_list),
            'num_files': all_files,
            'size_bytes': db_size,
            'size_mb': db_size / (1024 * 1024),
            'database_path': str(self.db_path),
        }
    
    # Private methods
    
    def _save_metadata(self, series_uid, metadata):
        """Save metadata for a series"""
        metadata_file = self.series_path / series_uid / "metadata.json"
        
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def _load_index(self):
        """Load database index"""
        if not self.index_file.exists():
            return {}
        
        with open(self.index_file, 'r') as f:
            return json.load(f)
    
    def _save_index(self, index):
        """Save database index"""
        with open(self.index_file, 'w') as f:
            json.dump(index, f, indent=2)
    
    def _add_to_index(self, series_uid, metadata):
        """Add series to index"""
        index = self._load_index()
        
        index[series_uid] = {
            'series_description': metadata['series_description'],
            'patient_name': metadata['patient_name'],
            'modality': metadata['modality'],
            'imported_date': metadata['imported_date'],
            'num_files': len(metadata['imported_files']),
        }
        
        self._save_index(index)
    
    def _remove_from_index(self, series_uid):
        """Remove series from index"""
        index = self._load_index()
        
        if series_uid in index:
            del index[series_uid]
            self._save_index(index)


# Example usage
if __name__ == "__main__":
    db = DICOMDatabase()
    print("\n" + "="*80)
    print("DICOM Database Example")
    print("="*80)
    
    stats = db.get_database_stats()
    print(f"\n📊 Database Stats:")
    print(f"   Series: {stats['num_series']}")
    print(f"   Files: {stats['num_files']}")
    print(f"   Size: {stats['size_mb']:.1f} MB")
