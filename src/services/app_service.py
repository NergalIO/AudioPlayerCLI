"""Application service - orchestrates all use cases."""

import logging
from pathlib import Path

from ..domain.models import AppState, BrowserState, BrowserItem, BrowserItemType
from .browser_service import BrowserService
from .playback_service import PlaybackService
from ..domain.ports import FileSystem

logger = logging.getLogger(__name__)


class AppService:
    """Main application service orchestrating browser and playback."""
    
    def __init__(
        self,
        browser_service: BrowserService,
        playback_service: PlaybackService,
        file_system: FileSystem
    ):
        """Initialize app service with dependencies."""
        self._browser_service = browser_service
        self._playback_service = playback_service
        self._fs = file_system
        self._state = AppState()
        # Initialize browser state
        self._state.browser = self._browser_service.refresh(self._state.browser)
    
    def handle_event(self, event: str) -> None:
        """Handle an input event."""
        if event == "QUIT":
            self._state.running = False
        elif event == "UP":
            if self._state.browser.selected_index > 0:
                self._state.browser.selected_index -= 1
        elif event == "DOWN":
            if self._state.browser.selected_index < len(self._state.browser.items) - 1:
                self._state.browser.selected_index += 1
        elif event == "LEFT":
            self._navigate_up()
        elif event == "ENTER":
            self._navigate_into()
        elif event == "SPACE":
            self._toggle_play_pause()
        elif event == "VOL_UP":
            self._playback_service.adjust_volume(0.1)
        elif event == "VOL_DOWN":
            self._playback_service.adjust_volume(-0.1)
    
    def _navigate_up(self) -> None:
        """Navigate to parent directory or show drives at root."""
        current_dir = self._state.browser.current_dir
        
        if self._fs.is_root_of_drive(current_dir):
            # Already at root - refresh to show drives
            self._state.browser.selected_index = 0
            self._state.browser = self._browser_service.refresh(self._state.browser)
        elif current_dir.parent != current_dir:
            # Navigate to parent
            self._state.browser.current_dir = current_dir.parent
            self._state.browser.selected_index = 0
            self._state.browser = self._browser_service.refresh(self._state.browser)
            # Stop playback when navigating
            self._playback_service.stop()
    
    def _navigate_into(self) -> None:
        """Navigate into directory/drive or select file."""
        if not self._state.browser.items:
            return
        
        if self._state.browser.selected_index >= len(self._state.browser.items):
            return
        
        item = self._state.browser.items[self._state.browser.selected_index]
        
        if item.item_type == BrowserItemType.DRIVE:
            # Navigate to another drive
            self._state.browser.current_dir = item.path
            self._state.browser.selected_index = 0
            self._state.browser = self._browser_service.refresh(self._state.browser)
            self._playback_service.stop()
        elif item.item_type == BrowserItemType.DIR:
            # Navigate into directory
            self._state.browser.current_dir = item.path
            self._state.browser.selected_index = 0
            self._state.browser = self._browser_service.refresh(self._state.browser)
            self._playback_service.stop()
        elif item.item_type == BrowserItemType.FILE:
            # It's a WAV file - load and play
            if self._playback_service.load(item.path):
                self._playback_service.toggle_play_pause()
    
    def _toggle_play_pause(self) -> None:
        """Toggle play/pause, loading file from selection if needed."""
        playback_state = self._playback_service.get_state()
        
        # If no file loaded, try to load from current selection
        if not playback_state.loaded_path:
            if self._state.browser.items and self._state.browser.selected_index < len(self._state.browser.items):
                item = self._state.browser.items[self._state.browser.selected_index]
                if item.item_type == BrowserItemType.FILE:
                    if not self._playback_service.load(item.path):
                        return
        
        self._playback_service.toggle_play_pause()
    
    def tick(self) -> None:
        """Update loop tick - sync playback state and refresh browser if needed."""
        # Sync playback state (check if finished)
        self._playback_service.sync_playing_state()
    
    def get_state(self) -> AppState:
        """Get current application state."""
        # Sync playback state into app state with computed elapsed time
        playback_state = self._playback_service.get_state()
        # Update elapsed time
        elapsed = self._playback_service.elapsed()
        # Create updated state with elapsed
        from ..domain.models import PlaybackState
        self._state.playback = PlaybackState(
            loaded_path=playback_state.loaded_path,
            is_playing=playback_state.is_playing,
            is_paused=playback_state.is_paused,
            volume=playback_state.volume,
            start_time=playback_state.start_time,
            paused_elapsed=playback_state.paused_elapsed,
            duration=playback_state.duration,
            elapsed=elapsed
        )
        return self._state
    
    def get_current_sound_duration(self) -> float:
        """Get duration of currently loaded sound (for UI display)."""
        sound = self._playback_service.get_current_sound()
        if sound and hasattr(sound, 'duration'):
            return sound.duration
        playback_state = self._playback_service.get_state()
        return playback_state.duration
    
    def cleanup(self) -> None:
        """Cleanup resources."""
        self._playback_service.stop()

