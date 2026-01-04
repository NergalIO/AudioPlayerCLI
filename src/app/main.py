"""Main entry point for the audio player application."""

import sys
import logging
from .composition_root import create_app, cleanup_app

logger = logging.getLogger(__name__)


def main() -> None:
    """Main entry point."""
    view = None
    try:
        view = create_app()
        view.run()
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
    finally:
        # Cleanup resources
        if view:
            try:
                view._app_service.cleanup()
            except Exception as e:
                logger.warning(f"Error during cleanup: {e}")
            cleanup_app(view)


if __name__ == "__main__":
    main()

