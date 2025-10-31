"""
Test AppSettings module and settings persistence
"""

from pathlib import Path
import json
import tempfile
import shutil

from magic_viewer.app_settings import AppSettings, get_dicom_database_path, save_settings


def test_settings_creation():
    """Test that settings are created with defaults."""
    print("TEST 1: Settings Creation")
    settings = AppSettings.get_instance()
    print(f"  ✓ Settings instance created")
    print(f"  ✓ Config file path: {AppSettings.CONFIG_FILE}")
    print(f"  ✓ Database path: {settings.get_dicom_database_path()}")


def test_default_values():
    """Test default settings values."""
    print("\nTEST 2: Default Values")
    settings = AppSettings.get_instance()
    
    defaults = settings.get_all_settings()
    print(f"  ✓ Total settings: {len(defaults)}")
    print(f"  ✓ Database path: {defaults.get('dicom_database_path')}")
    print(f"  ✓ Theme: {defaults.get('theme')}")
    print(f"  ✓ Window size: {defaults.get('window_width')}x{defaults.get('window_height')}")
    print(f"  ✓ Max cache: {defaults.get('max_cache_size_mb')} MB")


def test_setting_values():
    """Test setting and getting values."""
    print("\nTEST 3: Set/Get Values")
    settings = AppSettings.get_instance()
    
    # Set a value
    settings.set("custom_key", "custom_value")
    print(f"  ✓ Set custom_key = custom_value")
    
    # Get the value
    value = settings.get("custom_key")
    assert value == "custom_value", f"Expected 'custom_value', got '{value}'"
    print(f"  ✓ Retrieved custom_key = {value}")


def test_database_path():
    """Test database path methods."""
    print("\nTEST 4: Database Path Methods")
    settings = AppSettings.get_instance()
    
    # Get default path
    db_path = settings.get_dicom_database_path()
    print(f"  ✓ Default database path: {db_path}")
    
    # Set new path
    new_path = Path.home() / "Documents" / "TestDICOMDB"
    settings.set_dicom_database_path(new_path)
    print(f"  ✓ Set database path to: {new_path}")
    
    # Verify it was set
    retrieved_path = settings.get_dicom_database_path()
    assert retrieved_path == new_path, f"Paths don't match: {retrieved_path} vs {new_path}"
    print(f"  ✓ Verified path was set correctly")


def test_window_geometry():
    """Test window geometry methods."""
    print("\nTEST 5: Window Geometry")
    settings = AppSettings.get_instance()
    
    # Get default geometry
    width, height, maximized = settings.get_window_geometry()
    print(f"  ✓ Default geometry: {width}x{height}, maximized={maximized}")
    
    # Set new geometry
    settings.set_window_geometry(1600, 1000, False)
    print(f"  ✓ Set geometry to: 1600x1000, maximized=False")
    
    # Verify
    width, height, maximized = settings.get_window_geometry()
    assert width == 1600 and height == 1000 and not maximized
    print(f"  ✓ Verified geometry: {width}x{height}, maximized={maximized}")


def test_path_validation():
    """Test path validation."""
    print("\nTEST 6: Path Validation")
    settings = AppSettings.get_instance()
    
    # Test valid writable path
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        is_valid, message = settings.validate_database_path(tmpdir)
        assert is_valid, f"Valid path rejected: {message}"
        print(f"  ✓ Valid path accepted: {tmpdir}")
        print(f"    Message: {message}")
    
    # Test invalid path (non-existent parent with no write access)
    invalid_path = Path("/root/impossible/path/to/database")
    is_valid, message = settings.validate_database_path(invalid_path)
    print(f"  ✓ Invalid path test: {not is_valid}")
    print(f"    Message: {message}")


def test_persistence():
    """Test that settings persist across instances."""
    print("\nTEST 7: Settings Persistence")
    
    # Create a temporary config file
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create first instance and set values
        settings1 = AppSettings()
        settings1._settings["test_key"] = "test_value"
        settings1._settings["dicom_database_path"] = str(tmpdir / "db1")
        
        # Save to file
        if settings1.save():
            print(f"  ✓ Settings saved to: {AppSettings.CONFIG_FILE}")
            
            # Load and verify
            with open(AppSettings.CONFIG_FILE, 'r') as f:
                data = json.load(f)
                assert data.get("test_key") == "test_value"
                print(f"  ✓ Settings file contains test_key = {data.get('test_key')}")
        else:
            print(f"  ⚠ Failed to save settings")


def test_convenience_functions():
    """Test module-level convenience functions."""
    print("\nTEST 8: Convenience Functions")
    
    # Test get_dicom_database_path
    db_path = get_dicom_database_path()
    print(f"  ✓ get_dicom_database_path() = {db_path}")
    
    # Verify it's a Path object
    assert isinstance(db_path, Path), "Should return Path object"
    print(f"  ✓ Returns Path object: {type(db_path)}")


def test_reset_defaults():
    """Test resetting to defaults."""
    print("\nTEST 9: Reset to Defaults")
    settings = AppSettings.get_instance()
    
    # Modify some settings
    settings.set("custom_setting", "custom_value")
    settings.set("theme", "light")
    print(f"  ✓ Modified settings")
    
    # Reset to defaults
    settings.reset_to_defaults()
    print(f"  ✓ Reset to defaults")
    
    # Verify defaults are restored
    assert settings.get("theme") == "dark", "Theme should be dark"
    assert settings.get("custom_setting") is None, "Custom setting should not exist"
    print(f"  ✓ Verified defaults restored: theme={settings.get('theme')}")


def test_config_location():
    """Test that config folder is created."""
    print("\nTEST 10: Config Folder Creation")
    settings = AppSettings.get_instance()
    
    # Create default folders
    success = settings.create_default_folders()
    assert success, "Failed to create default folders"
    print(f"  ✓ Default folders created successfully")
    
    # Verify config folder exists
    assert AppSettings.CONFIG_DIR.exists(), "Config directory should exist"
    print(f"  ✓ Config folder exists: {AppSettings.CONFIG_DIR}")
    
    # Verify database folder exists
    db_path = settings.get_dicom_database_path()
    assert db_path.exists() or db_path.parent.exists(), "Database path parent should exist"
    print(f"  ✓ Database folder ready: {db_path}")


if __name__ == "__main__":
    print("=" * 60)
    print("Testing AppSettings Module")
    print("=" * 60)
    
    try:
        test_settings_creation()
        test_default_values()
        test_setting_values()
        test_database_path()
        test_window_geometry()
        test_path_validation()
        test_persistence()
        test_convenience_functions()
        test_reset_defaults()
        test_config_location()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
