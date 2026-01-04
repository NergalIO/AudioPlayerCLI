"""Monotonic clock implementation."""

import time
from typing import Protocol


class Clock:
    """Monotonic time provider."""
    
    def monotonic(self) -> float:
        """Get monotonic time in seconds."""
        return time.monotonic()

