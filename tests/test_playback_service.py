"""Unit tests for PlaybackService."""

import unittest
from unittest.mock import Mock, MagicMock
from pathlib import Path

from src.domain.models import PlaybackState
from src.services.playback_service import PlaybackService


class MockClock:
    """Mock clock for testing."""
    
    def __init__(self):
        self._time = 0.0
    
    def set_time(self, time: float):
        """Set current time."""
        self._time = time
    
    def advance(self, delta: float):
        """Advance time by delta."""
        self._time += delta
    
    def monotonic(self) -> float:
        """Get current time."""
        return self._time


class TestPlaybackService(unittest.TestCase):
    """Test cases for PlaybackService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_audio = Mock()
        self.mock_clock = MockClock()
        self.service = PlaybackService(self.mock_audio, self.mock_clock)
    
    def test_elapsed_not_playing(self):
        """Test elapsed time when not playing."""
        elapsed = self.service.elapsed()
        self.assertEqual(elapsed, 0.0)
    
    def test_elapsed_playing(self):
        """Test elapsed time calculation during playback."""
        # Load a file
        mock_sound = Mock()
        mock_sound.duration = 100.0
        self.mock_audio.load_wav.return_value = mock_sound
        
        path = Path("test.wav")
        self.service.load(path)
        
        # Start playback
        mock_handle = Mock()
        self.mock_audio.play.return_value = mock_handle
        self.mock_audio.is_playing.return_value = True
        
        self.mock_clock.set_time(100.0)
        self.service.toggle_play_pause()
        
        # Advance time
        self.mock_clock.advance(5.5)
        elapsed = self.service.elapsed()
        
        self.assertAlmostEqual(elapsed, 5.5, places=2)
    
    def test_elapsed_paused(self):
        """Test elapsed time when paused."""
        # Load and start playback
        mock_sound = Mock()
        mock_sound.duration = 100.0
        self.mock_audio.load_wav.return_value = mock_sound
        self.service.load(Path("test.wav"))
        
        mock_handle = Mock()
        self.mock_audio.play.return_value = mock_handle
        self.mock_audio.is_playing.return_value = True
        
        self.mock_clock.set_time(100.0)
        self.service.toggle_play_pause()  # Start
        
        self.mock_clock.advance(10.0)
        self.service.toggle_play_pause()  # Pause at 10 seconds
        
        # Elapsed should remain at paused time
        self.mock_clock.advance(5.0)  # Advance clock, but playback is paused
        elapsed = self.service.elapsed()
        
        self.assertAlmostEqual(elapsed, 10.0, places=2)
    
    def test_elapsed_resume(self):
        """Test elapsed time after resume from pause."""
        # Load and start playback
        mock_sound = Mock()
        mock_sound.duration = 100.0
        self.mock_audio.load_wav.return_value = mock_sound
        self.service.load(Path("test.wav"))
        
        mock_handle = Mock()
        self.mock_audio.play.return_value = mock_handle
        
        # Start at time 100
        self.mock_clock.set_time(100.0)
        # is_playing returns True during playback
        self.mock_audio.is_playing.return_value = True
        self.service.toggle_play_pause()  # Start
        
        # Play for 10 seconds
        self.mock_clock.advance(10.0)
        # is_playing still True (playing), so will pause
        self.service.toggle_play_pause()  # Pause at 10 seconds
        
        # After pause, is_playing returns False
        self.mock_audio.is_playing.return_value = False
        
        # Resume at time 120 (20 seconds after start)
        self.mock_clock.set_time(120.0)
        self.service.toggle_play_pause()  # Resume
        # After resume, is_playing returns True again
        self.mock_audio.is_playing.return_value = True
        
        # Advance 5 more seconds
        self.mock_clock.advance(5.0)
        elapsed = self.service.elapsed()
        
        # Should be 10 (paused) + 5 (new playback) = 15
        self.assertAlmostEqual(elapsed, 15.0, places=2)
    
    def test_load_file(self):
        """Test loading a file."""
        mock_sound = Mock()
        mock_sound.duration = 120.5
        self.mock_audio.load_wav.return_value = mock_sound
        
        path = Path("test.wav")
        result = self.service.load(path)
        
        self.assertTrue(result)
        state = self.service.get_state()
        self.assertEqual(state.loaded_path, path)
        self.assertEqual(state.duration, 120.5)
        self.assertFalse(state.is_playing)
        self.assertFalse(state.is_paused)
    
    def test_set_volume(self):
        """Test setting volume."""
        self.service.set_volume(0.75)
        
        state = self.service.get_state()
        self.assertEqual(state.volume, 0.75)
        
        # Test clamping
        self.service.set_volume(1.5)
        state = self.service.get_state()
        self.assertEqual(state.volume, 1.0)
        
        self.service.set_volume(-0.5)
        state = self.service.get_state()
        self.assertEqual(state.volume, 0.0)
    
    def test_adjust_volume(self):
        """Test adjusting volume by delta."""
        self.service.set_volume(0.5)
        self.service.adjust_volume(0.2)
        
        state = self.service.get_state()
        self.assertAlmostEqual(state.volume, 0.7, places=2)
        
        self.service.adjust_volume(-0.3)
        state = self.service.get_state()
        self.assertAlmostEqual(state.volume, 0.4, places=2)
    
    def test_sync_playing_state_finished(self):
        """Test syncing state when playback finishes."""
        # Load and start playback
        mock_sound = Mock()
        self.mock_audio.load_wav.return_value = mock_sound
        self.service.load(Path("test.wav"))
        
        mock_handle = Mock()
        self.mock_audio.play.return_value = mock_handle
        self.mock_audio.is_playing.return_value = True
        self.service.toggle_play_pause()
        
        # Simulate playback finished
        self.mock_audio.is_playing.return_value = False
        self.service.sync_playing_state()
        
        state = self.service.get_state()
        self.assertFalse(state.is_playing)
        self.assertFalse(state.is_paused)


if __name__ == "__main__":
    unittest.main()

