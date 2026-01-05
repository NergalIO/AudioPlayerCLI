"""Port interfaces (Protocols) for dependency injection."""

from typing import Protocol, Optional, Any
from pathlib import Path


class AudioBackend(Protocol):
    """Audio playback backend interface."""
    
    def start(self) -> None:
        """Initialize the audio engine."""
        ...
    
    def shutdown(self) -> None:
        """Shutdown the audio engine."""
        ...
    
    def load(self, path: str) -> Any:
        """Load an audio file (WAV, MP3) and return a sound object."""
        ...
    
    def play(self, sound: Any, volume: float) -> Any:
        """Start playing a sound and return a handle."""
        ...
    
    def pause(self, handle: Any) -> None:
        """Pause playback."""
        ...
    
    def resume(self, handle: Any) -> None:
        """Resume playback."""
        ...
    
    def stop(self, handle: Any) -> None:
        """Stop playback."""
        ...
    
    def is_playing(self, handle: Any) -> bool:
        """Check if playback is active."""
        ...
    
    def set_volume(self, handle: Any, volume: float) -> None:
        """Set playback volume."""
        ...


class FileSystem(Protocol):
    """File system operations interface."""
    
    def list_dir(self, path: Path) -> list[Path]:
        """List directory contents."""
        ...
    
    def is_dir(self, path: Path) -> bool:
        """Check if path is a directory."""
        ...
    
    def is_file(self, path: Path) -> bool:
        """Check if path is a file."""
        ...
    
    def exists(self, path: Path) -> bool:
        """Check if path exists."""
        ...
    
    def get_drives(self) -> list[Path]:
        """Get list of available drives (Windows)."""
        ...
    
    def is_root_of_drive(self, path: Path) -> bool:
        """Check if path is the root of a drive."""
        ...


class InputEvent(Protocol):
    """Input event type."""
    ...


class InputSource(Protocol):
    """Input source interface for keyboard events."""
    
    def poll(self) -> list[str]:
        """
        Poll for input events.
        Returns list of event strings: UP, DOWN, LEFT, ENTER, SPACE, VOL_UP, VOL_DOWN, QUIT
        """
        ...


class Clock(Protocol):
    """Time provider interface."""
    
    def monotonic(self) -> float:
        """Get monotonic time in seconds."""
        ...

