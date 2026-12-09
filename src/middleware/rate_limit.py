"""In-memory sliding-window rate limiter for generation endpoints."""

import threading
import time
from collections import deque

from fastapi import HTTPException, Request, status

from src.config import settings


class SlidingWindowRateLimiter:
    """Thread-safe per-client sliding-window rate limiter."""

    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._buckets: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str, now: float | None = None) -> tuple[bool, int]:
        """Check whether `key` is within the rate limit.

        Returns:
            (allowed, retry_after_seconds)
        """
        ts = time.monotonic() if now is None else now
        cutoff = ts - self.window_seconds

        with self._lock:
            bucket = self._buckets.setdefault(key, deque())
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()

            if len(bucket) >= self.max_requests:
                retry_after = max(1, int(self.window_seconds - (ts - bucket[0])) + 1)
                return False, retry_after

            bucket.append(ts)
            return True, 0

    def reset(self) -> None:
        """Clear all tracked buckets (useful for tests)."""
        with self._lock:
            self._buckets.clear()


_limiter: SlidingWindowRateLimiter | None = None
_limiter_lock = threading.Lock()


def get_rate_limiter() -> SlidingWindowRateLimiter:
    """Return the shared rate limiter singleton."""
    global _limiter
    if _limiter is None:
        with _limiter_lock:
            if _limiter is None:
                _limiter = SlidingWindowRateLimiter(
                    max_requests=settings.rate_limit_requests,
                    window_seconds=settings.rate_limit_window_seconds,
                )
    return _limiter


async def enforce_rate_limit(request: Request) -> None:
    """FastAPI dependency that enforces per-IP rate limiting."""
    client_ip = request.client.host if request.client else "unknown"
    allowed, retry_after = get_rate_limiter().check(client_ip)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )
