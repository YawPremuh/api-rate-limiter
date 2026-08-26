"""In-memory sliding-window rate limiter."""

from collections import defaultdict, deque
from dataclasses import dataclass
from threading import Lock
from time import time_ns
from typing import Callable


@dataclass(frozen=True)
class RateLimitResult:
    allowed: bool
    limit: int
    remaining: int
    retry_after: float


class SlidingWindowRateLimiter:
    """Limit requests per key using timestamped request logs."""

    def __init__(
        self,
        max_requests: int,
        window_seconds: float,
        clock_ns: Callable[[], int] = time_ns,
    ) -> None:
        if max_requests < 1:
            raise ValueError("max_requests must be at least 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        self.max_requests = max_requests
        self.window_ns = int(window_seconds * 1_000_000_000)
        self._clock_ns = clock_ns
        self._requests: dict[str, deque[int]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str) -> RateLimitResult:
        """Record an allowed request and return the key's current limit state."""
        now = self._clock_ns()
        cutoff = now - self.window_ns
        with self._lock:
            request_log = self._requests[key]
            while request_log and request_log[0] <= cutoff:
                request_log.popleft()
            if len(request_log) >= self.max_requests:
                retry_after = (request_log[0] + self.window_ns - now) / 1_000_000_000
                return RateLimitResult(False, self.max_requests, 0, retry_after)
            request_log.append(now)
            return RateLimitResult(True, self.max_requests, self.max_requests - len(request_log), 0.0)
