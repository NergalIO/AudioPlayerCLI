"""Domain models for the audio player."""

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional


class BrowserItemType(Enum):
    """Type of browser item."""
    DRIVE = "drive"
    DIR = "dir"
    FILE = "file"


@dataclass
class BrowserItem:
    """Represents an item in the browser (drive, directory, or file)."""
    item_type: BrowserItemType
    path: Path
    display_name: str


@dataclass
class BrowserState:
    """State of the file browser."""
    current_dir: Path
    items: list[BrowserItem] = field(default_factory=list)
    selected_index: int = 0


@dataclass
class PlaybackState:
    """State of audio playback."""
    loaded_path: Optional[Path] = None
    is_playing: bool = False
    is_paused: bool = False
    volume: float = 1.0
    start_time: float = 0.0
    paused_elapsed: float = 0.0
    duration: float = 0.0
    elapsed: float = 0.0  # Current elapsed time (computed)


@dataclass
class AppState:
    """Application state combining browser and playback."""
    running: bool = True
    browser: BrowserState = field(default_factory=lambda: BrowserState(current_dir=Path.cwd()))
    playback: PlaybackState = field(default_factory=PlaybackState)

