"""Unit tests for BrowserService."""

import unittest
from unittest.mock import Mock, MagicMock
from pathlib import Path

from src.domain.models import BrowserState, BrowserItemType
from src.services.browser_service import BrowserService


class TestBrowserService(unittest.TestCase):
    """Test cases for BrowserService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_fs = Mock()
        self.service = BrowserService(self.mock_fs)
    
    def test_refresh_normal_directory(self):
        """Test refreshing browser in normal directory."""
        current_dir = Path("C:/Music")
        browser_state = BrowserState(current_dir=current_dir)
        
        # Mock file system
        dir1 = Path("C:/Music/Folder1")
        dir2 = Path("C:/Music/Folder2")
        file1 = Path("C:/Music/song1.wav")
        file2 = Path("C:/Music/song2.wav")
        file3 = Path("C:/Music/readme.txt")
        
        self.mock_fs.is_root_of_drive.return_value = False
        self.mock_fs.list_dir.return_value = [dir2, file2, dir1, file1, file3]
        self.mock_fs.is_dir.side_effect = lambda p: p in [dir1, dir2]
        self.mock_fs.is_file.side_effect = lambda p: p in [file1, file2, file3]
        
        result = self.service.refresh(browser_state)
        
        # Should have directories first, then WAV files only
        self.assertEqual(len(result.items), 4)
        self.assertEqual(result.items[0].item_type, BrowserItemType.DIR)
        self.assertEqual(result.items[0].path, dir1)  # Sorted
        self.assertEqual(result.items[1].item_type, BrowserItemType.DIR)
        self.assertEqual(result.items[1].path, dir2)
        self.assertEqual(result.items[2].item_type, BrowserItemType.FILE)
        self.assertEqual(result.items[2].path, file1)  # Sorted
        self.assertEqual(result.items[3].item_type, BrowserItemType.FILE)
        self.assertEqual(result.items[3].path, file2)
    
    def test_refresh_root_drive(self):
        """Test refreshing browser at root of drive."""
        current_dir = Path("C:\\")
        browser_state = BrowserState(current_dir=current_dir)
        
        # Mock file system
        drive_d = Path("D:\\")
        drive_e = Path("E:\\")
        dir1 = Path("C:\\Windows")
        file1 = Path("C:\\boot.ini")
        
        self.mock_fs.is_root_of_drive.return_value = True
        self.mock_fs.get_drives.return_value = [Path("C:\\"), drive_d, drive_e]
        self.mock_fs.list_dir.return_value = [dir1, file1]
        self.mock_fs.is_dir.side_effect = lambda p: p == dir1
        self.mock_fs.is_file.side_effect = lambda p: p == file1
        
        result = self.service.refresh(browser_state)
        
        # Should have other drives first, then directories, then files
        self.assertGreater(len(result.items), 0)
        # First items should be drives (excluding current)
        drive_items = [item for item in result.items if item.item_type == BrowserItemType.DRIVE]
        self.assertEqual(len(drive_items), 2)  # D and E, not C
        # Should have directories and files after
        dir_items = [item for item in result.items if item.item_type == BrowserItemType.DIR]
        file_items = [item for item in result.items if item.item_type == BrowserItemType.FILE]
        self.assertEqual(len(dir_items), 1)
        self.assertEqual(len(file_items), 0)  # No WAV files
    
    def test_refresh_adjusts_selected_index(self):
        """Test that selected index is adjusted if out of bounds."""
        current_dir = Path("C:/Music")
        browser_state = BrowserState(current_dir=current_dir, selected_index=10)
        
        self.mock_fs.is_root_of_drive.return_value = False
        self.mock_fs.list_dir.return_value = []
        
        result = self.service.refresh(browser_state)
        
        self.assertEqual(result.selected_index, 0)
    
    def test_refresh_empty_directory(self):
        """Test refreshing empty directory."""
        current_dir = Path("C:/Empty")
        browser_state = BrowserState(current_dir=current_dir)
        
        self.mock_fs.is_root_of_drive.return_value = False
        self.mock_fs.list_dir.return_value = []
        
        result = self.service.refresh(browser_state)
        
        self.assertEqual(len(result.items), 0)
    
    def test_refresh_permission_error(self):
        """Test handling of permission errors."""
        current_dir = Path("C:/Restricted")
        browser_state = BrowserState(current_dir=current_dir)
        
        self.mock_fs.is_root_of_drive.return_value = False
        self.mock_fs.list_dir.side_effect = PermissionError("Access denied")
        
        result = self.service.refresh(browser_state)
        
        # Should return empty items list, not crash
        self.assertEqual(len(result.items), 0)


if __name__ == "__main__":
    unittest.main()

