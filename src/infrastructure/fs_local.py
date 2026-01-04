"""Local file system implementation."""

import string
import logging
from pathlib import Path
from typing import List

logger = logging.getLogger(__name__)


class LocalFileSystem:
    """Local file system operations implementation."""
    
    def list_dir(self, path: Path) -> List[Path]:
        """List directory contents."""
        try:
            return list(path.iterdir())
        except (PermissionError, OSError) as e:
            logger.warning(f"Failed to list directory {path}: {e}")
            return []
    
    def is_dir(self, path: Path) -> bool:
        """Check if path is a directory."""
        try:
            return path.is_dir()
        except (OSError, PermissionError):
            return False
    
    def is_file(self, path: Path) -> bool:
        """Check if path is a file."""
        try:
            return path.is_file()
        except (OSError, PermissionError):
            return False
    
    def exists(self, path: Path) -> bool:
        """Check if path exists."""
        try:
            return path.exists()
        except (OSError, PermissionError):
            return False
    
    def get_drives(self) -> List[Path]:
        """Get list of available drives on Windows."""
        drives = []
        for letter in string.ascii_uppercase:
            drive_path = Path(f"{letter}:\\")
            if drive_path.exists():
                drives.append(drive_path)
        return drives
    
    def is_root_of_drive(self, path: Path) -> bool:
        """Check if path is the root of a drive (e.g., C:\\)."""
        try:
            # On Windows, root of drive has parent equal to itself
            # or has parts like ['C:', '\\'] or just drive letter
            path_str = str(path)
            # Check if path is exactly like "C:\" or "C:/"
            return (path == path.parent) or (
                len(path.parts) <= 2 and 
                path.drive and 
                (path_str.endswith('\\') or path_str.endswith('/'))
            )
        except Exception as e:
            logger.warning(f"Error checking root of drive for {path}: {e}")
            return False

