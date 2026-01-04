"""MSVCRT-based input source for Windows."""

import msvcrt
from typing import List
import logging

logger = logging.getLogger(__name__)


class MsvcrtInputSource:
    """Windows keyboard input source using msvcrt."""
    
    def poll(self) -> List[str]:
        """
        Poll for input events.
        Returns list of event strings: UP, DOWN, LEFT, ENTER, SPACE, VOL_UP, VOL_DOWN, QUIT
        """
        events = []
        
        if not msvcrt.kbhit():
            return events
        
        try:
            key = msvcrt.getch()
            
            # Handle special keys (arrow keys, function keys, etc.)
            if key == b'\xe0' or key == b'\x00':
                # This is a special key, get the next byte
                try:
                    key2 = msvcrt.getch()
                    # Map Windows arrow key codes
                    if key2 == b'H' or key2 == 72:  # Up arrow
                        events.append("UP")
                    elif key2 == b'P' or key2 == 80:  # Down arrow
                        events.append("DOWN")
                    elif key2 == b'K' or key2 == 75:  # Left arrow
                        events.append("LEFT")
                    elif key2 == b'M' or key2 == 77:  # Right arrow
                        pass  # Not used
                except Exception as e:
                    logger.warning(f"Error reading special key: {e}")
            else:
                # Regular key, try to decode
                try:
                    key_str = key.decode('utf-8').lower()
                    if key_str == 'q':
                        events.append("QUIT")
                    elif key_str == '\r' or key_str == '\n':
                        events.append("ENTER")
                    elif key_str == ' ':
                        events.append("SPACE")
                    elif key_str == '+' or key_str == '=':
                        events.append("VOL_UP")
                    elif key_str == '-' or key_str == '_':
                        events.append("VOL_DOWN")
                except (UnicodeDecodeError, AttributeError):
                    # Handle byte values directly
                    if key == b'\r' or key == b'\n':  # Enter
                        events.append("ENTER")
                    elif key == b' ':  # Space
                        events.append("SPACE")
                    elif key == b'q' or key == b'Q':
                        events.append("QUIT")
                    elif key == b'+' or key == b'=':
                        events.append("VOL_UP")
                    elif key == b'-' or key == b'_':
                        events.append("VOL_DOWN")
        except Exception as e:
            logger.warning(f"Error reading input: {e}")
        
        return events

