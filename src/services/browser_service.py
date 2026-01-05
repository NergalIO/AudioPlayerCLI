"""Browser service for file system navigation."""

import logging
from pathlib import Path
from typing import List

from ..domain.models import BrowserState, BrowserItem, BrowserItemType
from ..domain.ports import FileSystem

logger = logging.getLogger(__name__)


class BrowserService:
    """Service for managing file browser state."""
    
    def __init__(self, file_system: FileSystem):
        """Initialize browser service with file system dependency."""
        self._fs = file_system
    
    def refresh(self, browser_state: BrowserState) -> BrowserState:
        """
        Refresh browser state by reading current directory.
        Returns updated BrowserState.
        """
        items: List[BrowserItem] = []
        drives: List[Path] = []
        directories: List[Path] = []
        files: List[Path] = []
        
        try:
            # Check if we're at the root of a drive
            if self._fs.is_root_of_drive(browser_state.current_dir):
                # At drive root - show other drives
                all_drives = self._fs.get_drives()
                # Filter out current drive
                drives = [d for d in all_drives if str(d) != str(browser_state.current_dir)]
                
                # Try to list current directory contents
                try:
                    all_items = self._fs.list_dir(browser_state.current_dir)
                    # Sort: directories first, then files
                    sorted_items = sorted(all_items, key=lambda x: (not self._fs.is_dir(x), x.name.lower()))
                    directories = [item for item in sorted_items if self._fs.is_dir(item)]
                    files = [item for item in sorted_items if self._fs.is_file(item) and item.suffix.lower() in ('.wav', '.mp3')]
                except PermissionError as e:
                    logger.warning(f"Permission denied accessing {browser_state.current_dir}: {e}")
                
                # Combined: drives first, then directories, then files
                items.extend(BrowserItem(BrowserItemType.DRIVE, drive, str(drive)) for drive in drives)
                items.extend(BrowserItem(BrowserItemType.DIR, dir_path, dir_path.name) for dir_path in directories)
                items.extend(BrowserItem(BrowserItemType.FILE, file_path, file_path.name) for file_path in files)
            else:
                # Normal directory - show subdirectories and files
                all_items = self._fs.list_dir(browser_state.current_dir)
                # Sort: directories first, then files
                sorted_items = sorted(all_items, key=lambda x: (not self._fs.is_dir(x), x.name.lower()))
                directories = [item for item in sorted_items if self._fs.is_dir(item)]
                files = [item for item in sorted_items if self._fs.is_file(item) and item.suffix.lower() in ('.wav', '.mp3')]
                
                items.extend(BrowserItem(BrowserItemType.DIR, dir_path, dir_path.name) for dir_path in directories)
                items.extend(BrowserItem(BrowserItemType.FILE, file_path, file_path.name) for file_path in files)
        except Exception as e:
            logger.error(f"Error refreshing browser state: {e}")
            items = []
        
        # Adjust selected index if needed
        selected_index = browser_state.selected_index
        if selected_index >= len(items):
            selected_index = max(0, len(items) - 1)
        
        return BrowserState(
            current_dir=browser_state.current_dir,
            items=items,
            selected_index=selected_index
        )

