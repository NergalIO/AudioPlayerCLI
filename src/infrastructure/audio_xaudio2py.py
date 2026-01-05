"""XAudio2Py audio backend adapter."""

import logging
from typing import Any, Optional
from xaudio2py import AudioEngine
from xaudio2py.api.engine import PlaybackHandle

logger = logging.getLogger(__name__)


class XAudio2PyBackend:
    """Audio backend adapter for xaudio2py."""
    
    def __init__(self):
        """Initialize the audio engine."""
        self._engine: Optional[AudioEngine] = None
        self._started = False
    
    def start(self) -> None:
        """Initialize the audio engine."""
        if not self._started:
            try:
                self._engine = AudioEngine()
                self._engine.start()
                self._started = True
            except Exception as e:
                logger.error(f"Failed to start audio engine: {e}")
                raise
    
    def shutdown(self) -> None:
        """Shutdown the audio engine."""
        if self._engine and self._started:
            try:
                self._engine.shutdown()
                self._started = False
            except Exception as e:
                logger.warning(f"Error shutting down audio engine: {e}")
    
    def load(self, path: str) -> Any:
        """Load an audio file (WAV, MP3) and return a sound object."""
        if not self._engine:
            raise RuntimeError("Audio engine not started")
        try:
            return self._engine.load(path)
        except Exception as e:
            logger.error(f"Failed to load audio file {path}: {e}")
            raise
    
    def play(self, sound: Any, volume: float) -> PlaybackHandle:
        """Start playing a sound and return a handle."""
        if not self._engine:
            raise RuntimeError("Audio engine not started")
        try:
            return self._engine.play(sound, volume=volume)
        except Exception as e:
            logger.error(f"Failed to play sound: {e}")
            raise
    
    def pause(self, handle: PlaybackHandle) -> None:
        """Pause playback."""
        if not self._engine:
            return
        try:
            self._engine.pause(handle)
        except Exception as e:
            logger.warning(f"Error pausing playback: {e}")
    
    def resume(self, handle: PlaybackHandle) -> None:
        """Resume playback."""
        if not self._engine:
            return
        try:
            self._engine.resume(handle)
        except Exception as e:
            logger.warning(f"Error resuming playback: {e}")
    
    def stop(self, handle: PlaybackHandle) -> None:
        """Stop playback."""
        if not self._engine:
            return
        try:
            self._engine.stop(handle)
        except Exception as e:
            logger.warning(f"Error stopping playback: {e}")
    
    def is_playing(self, handle: PlaybackHandle) -> bool:
        """Check if playback is active."""
        if not self._engine:
            return False
        try:
            return self._engine.is_playing(handle)
        except Exception as e:
            logger.warning(f"Error checking playback state: {e}")
            return False
    
    def set_volume(self, handle: PlaybackHandle, volume: float) -> None:
        """Set playback volume."""
        if not self._engine:
            return
        try:
            self._engine.set_volume(handle, volume)
        except Exception as e:
            logger.warning(f"Error setting volume: {e}")

