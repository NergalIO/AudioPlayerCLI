"""Playback service for audio control."""

import logging
from pathlib import Path
from typing import Optional, Any

from ..domain.models import PlaybackState
from ..domain.ports import AudioBackend, Clock

logger = logging.getLogger(__name__)


class PlaybackService:
    """Service for managing audio playback."""
    
    def __init__(self, audio_backend: AudioBackend, clock: Clock):
        """Initialize playback service with audio backend and clock dependencies."""
        self._audio = audio_backend
        self._clock = clock
        self._current_sound: Optional[Any] = None
        self._playback_handle: Optional[Any] = None
        self._state = PlaybackState()
    
    def load(self, path: Path) -> bool:
        """Load an audio file (WAV, MP3)."""
        try:
            # Stop current playback if any
            if self._playback_handle:
                self._audio.stop(self._playback_handle)
                self._playback_handle = None
            
            # Load new file
            self._current_sound = self._audio.load(str(path))
            
            # Reset state
            self._state.loaded_path = path
            self._state.is_playing = False
            self._state.is_paused = False
            self._state.start_time = 0.0
            self._state.paused_elapsed = 0.0
            
            # Get duration if available
            if hasattr(self._current_sound, 'duration'):
                self._state.duration = self._current_sound.duration
            else:
                self._state.duration = 0.0
            
            self._playback_handle = None
            return True
        except Exception as e:
            logger.error(f"Error loading file {path}: {e}")
            return False
    
    def toggle_play_pause(self) -> bool:
        """Toggle play/pause. Returns True if operation succeeded."""
        if not self._current_sound:
            return False
        
        try:
            if not self._playback_handle or not self._audio.is_playing(self._playback_handle):
                if self._playback_handle and self._state.is_paused:
                    # Resume from pause
                    self._audio.resume(self._playback_handle)
                    # Adjust start_time to continue from where we paused
                    self._state.start_time = self._clock.monotonic() - self._state.paused_elapsed
                    self._state.is_playing = True
                    self._state.is_paused = False
                elif not self._playback_handle:
                    # Start new playback
                    self._playback_handle = self._audio.play(self._current_sound, volume=self._state.volume)
                    self._state.start_time = self._clock.monotonic()
                    self._state.is_playing = True
                    self._state.is_paused = False
                    self._state.paused_elapsed = 0.0
            else:
                # Pause
                self._audio.pause(self._playback_handle)
                self._state.paused_elapsed = self.elapsed()
                self._state.is_playing = False
                self._state.is_paused = True
            
            return True
        except Exception as e:
            logger.error(f"Error toggling play/pause: {e}")
            return False
    
    def stop(self) -> None:
        """Stop playback."""
        if self._playback_handle:
            try:
                self._audio.stop(self._playback_handle)
            except Exception as e:
                logger.warning(f"Error stopping playback: {e}")
            self._playback_handle = None
        
        self._state.is_playing = False
        self._state.is_paused = False
        self._state.start_time = 0.0
        self._state.paused_elapsed = 0.0
    
    def set_volume(self, volume: float) -> None:
        """Set volume (0.0 to 1.0)."""
        self._state.volume = max(0.0, min(1.0, volume))
        if self._playback_handle:
            try:
                self._audio.set_volume(self._playback_handle, self._state.volume)
            except Exception as e:
                logger.warning(f"Error setting volume: {e}")
    
    def adjust_volume(self, delta: float) -> None:
        """Adjust volume by delta amount."""
        new_volume = self._state.volume + delta
        self.set_volume(new_volume)
    
    def elapsed(self) -> float:
        """Get elapsed playback time in seconds."""
        if not self._current_sound:
            return 0.0
        
        if self._state.is_paused:
            return self._state.paused_elapsed
        
        if self._playback_handle and self._state.start_time > 0:
            return self._clock.monotonic() - self._state.start_time
        
        return 0.0
    
    def sync_playing_state(self) -> None:
        """Check if playback has finished and update state accordingly."""
        if self._playback_handle and not self._state.is_paused:
            try:
                if not self._audio.is_playing(self._playback_handle):
                    # Playback finished
                    self._state.is_playing = False
                    self._playback_handle = None
                    self._state.start_time = 0.0
                    self._state.paused_elapsed = 0.0
            except Exception as e:
                logger.warning(f"Error syncing playback state: {e}")
    
    def get_state(self) -> PlaybackState:
        """Get current playback state."""
        return self._state
    
    def get_current_sound(self) -> Optional[Any]:
        """Get current sound object (for duration access)."""
        return self._current_sound

