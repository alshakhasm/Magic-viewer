"""
Library Persistence Module
Saves and loads library state (patients, studies, volumes) to/from JSON file
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any


class LibraryPersistence:
    """Handle saving and loading library state"""
    
    # Store library data in user's home directory
    LIBRARY_DATA_FILE = os.path.expanduser("~/.magic_viewer_library.json")
    
    @staticmethod
    def save_library_state(volumes_data: Dict[str, Any]) -> bool:
        """
        Save library state to JSON file
        
        Args:
            volumes_data: Dict with volume_id as key, volume_info as value
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Convert to a JSON-serializable format
            library_state = {
                "volumes": volumes_data,
                "version": "1.0"
            }
            
            with open(LibraryPersistence.LIBRARY_DATA_FILE, 'w') as f:
                json.dump(library_state, f, indent=2, default=str)
            
            print(f"✅ Library saved: {LibraryPersistence.LIBRARY_DATA_FILE}")
            return True
        except Exception as e:
            print(f"❌ Error saving library: {e}")
            return False
    
    @staticmethod
    def load_library_state() -> Dict[str, Any]:
        """
        Load library state from JSON file
        
        Returns:
            Dict with volumes data, or empty dict if file doesn't exist
        """
        try:
            if not os.path.exists(LibraryPersistence.LIBRARY_DATA_FILE):
                print(f"📝 No saved library found. Creating new one at:")
                print(f"   {LibraryPersistence.LIBRARY_DATA_FILE}")
                return {}
            
            with open(LibraryPersistence.LIBRARY_DATA_FILE, 'r') as f:
                library_state = json.load(f)
            
            volumes = library_state.get("volumes", {})
            print(f"✅ Library loaded: {len(volumes)} volumes found")
            return volumes
        except Exception as e:
            print(f"❌ Error loading library: {e}")
            return {}
    
    @staticmethod
    def add_volume_to_library(volumes_data: Dict[str, Any], 
                             volume_id: str, volume_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add a volume to the volumes data and save
        
        Args:
            volumes_data: Current volumes dict
            volume_id: Unique identifier for volume
            volume_info: Volume metadata
            
        Returns:
            Updated volumes dict
        """
        volumes_data[volume_id] = volume_info
        LibraryPersistence.save_library_state(volumes_data)
        return volumes_data
    
    @staticmethod
    def remove_volume_from_library(volumes_data: Dict[str, Any], 
                                   volume_id: str) -> Dict[str, Any]:
        """
        Remove a volume from the volumes data and save
        
        Args:
            volumes_data: Current volumes dict
            volume_id: Unique identifier for volume
            
        Returns:
            Updated volumes dict
        """
        if volume_id in volumes_data:
            del volumes_data[volume_id]
            LibraryPersistence.save_library_state(volumes_data)
        return volumes_data
    
    @staticmethod
    def clear_library() -> bool:
        """
        Clear all saved library data
        
        Returns:
            True if successful
        """
        try:
            if os.path.exists(LibraryPersistence.LIBRARY_DATA_FILE):
                os.remove(LibraryPersistence.LIBRARY_DATA_FILE)
                print(f"✅ Library cleared")
            return True
        except Exception as e:
            print(f"❌ Error clearing library: {e}")
            return False
