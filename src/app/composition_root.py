"""Composition root - dependency injection container."""

import logging
import sys

from ..infrastructure.audio_xaudio2py import XAudio2PyBackend
from ..infrastructure.fs_local import LocalFileSystem
from ..infrastructure.input_msvcrt import MsvcrtInputSource
from ..infrastructure.clock import Clock
from ..services.browser_service import BrowserService
from ..services.playback_service import PlaybackService
from ..services.app_service import AppService
from ..ui.rich_renderer import RichRenderer
from ..ui.rich_view import RichView

# Configure logging
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def create_app() -> RichView:
    """
    Create and wire up all dependencies.
    Returns the main view to run.
    """
    try:
        # Infrastructure layer
        audio_backend = XAudio2PyBackend()
        audio_backend.start()
        
        file_system = LocalFileSystem()
        input_source = MsvcrtInputSource()
        clock = Clock()
        
        # Services layer
        browser_service = BrowserService(file_system)
        playback_service = PlaybackService(audio_backend, clock)
        app_service = AppService(browser_service, playback_service, file_system)
        
        # UI layer
        renderer = RichRenderer()
        view = RichView(app_service, input_source, renderer)
        
        return view
    except Exception as e:
        logger.error(f"Failed to create app: {e}", exc_info=True)
        sys.exit(1)


def cleanup_app(view: RichView) -> None:
    """Cleanup resources on exit."""
    try:
        # Get audio backend from playback service
        app_service = view._app_service
        playback_service = app_service._playback_service
        # Stop playback (already done in app_service.cleanup())
        
        # Get audio backend and shutdown
        audio_backend = playback_service._audio
        audio_backend.shutdown()
    except Exception as e:
        logger.warning(f"Error during cleanup: {e}")

