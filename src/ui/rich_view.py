"""Rich view - manages Live loop and event handling."""

import time
import threading
import logging
from rich.live import Live

from .rich_renderer import RichRenderer
from ..services.app_service import AppService
from ..domain.ports import InputSource

logger = logging.getLogger(__name__)


class RichView:
    """View that manages Rich Live loop and connects to app service."""
    
    def __init__(self, app_service: AppService, input_source: InputSource, renderer: RichRenderer):
        """Initialize view with dependencies."""
        self._app_service = app_service
        self._input_source = input_source
        self._renderer = renderer
        self._running = True
    
    def run(self) -> None:
        """Run the main UI loop."""
        layout = self._renderer.create_layout()
        
        # Background update thread
        def update_loop():
            """Background update loop."""
            while self._running:
                time.sleep(0.1)
                self._app_service.tick()
        
        update_thread = threading.Thread(target=update_loop, daemon=True)
        update_thread.start()
        
        try:
            with Live(layout, refresh_per_second=10, screen=True) as live:
                while self._running:
                    # Get current state
                    state = self._app_service.get_state()
                    self._running = state.running
                    
                    # Get sound duration if available
                    sound_duration = self._app_service.get_current_sound_duration()
                    
                    # Update UI
                    self._renderer.update_layout(layout, state, sound_duration)
                    
                    # Check for keyboard input (non-blocking)
                    events = self._input_source.poll()
                    for event in events:
                        self._app_service.handle_event(event)
                        # Check if app should exit
                        state = self._app_service.get_state()
                        self._running = state.running
                    
                    time.sleep(0.05)  # Small delay to reduce CPU usage
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
        except Exception as e:
            logger.error(f"Error in view loop: {e}", exc_info=True)
        finally:
            self._running = False

