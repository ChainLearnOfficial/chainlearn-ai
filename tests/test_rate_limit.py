"""Tests for the sliding-window rate limiter."""

import asyncio
from types import SimpleNamespace

from src.middleware.rate_limit import SlidingWindowRateLimiter, enforce_rate_limit, get_rate_limiter


def test_rate_limiter_blocks_after_limit():
    limiter = SlidingWindowRateLimiter(max_requests=3, window_seconds=60)
    assert limiter.check("1.2.3.4", now=100.0) == (True, 0)
    assert limiter.check("1.2.3.4", now=101.0) == (True, 0)
    assert limiter.check("1.2.3.4", now=102.0) == (True, 0)
    allowed, retry_after = limiter.check("1.2.3.4", now=103.0)
    assert not allowed
    assert retry_after >= 1


def test_rate_limiter_resets_after_window():
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=10)
    assert limiter.check("1.2.3.4", now=10.0)[0] is True
    assert limiter.check("1.2.3.4", now=11.0)[0] is True
    assert limiter.check("1.2.3.4", now=12.0)[0] is False
    # After window expires
    assert limiter.check("1.2.3.4", now=21.0)[0] is True


def test_rate_limiter_isolates_clients():
    limiter = SlidingWindowRateLimiter(max_requests=1, window_seconds=60)
    assert limiter.check("10.0.0.1", now=1.0)[0] is True
    assert limiter.check("10.0.0.1", now=2.0)[0] is False
    assert limiter.check("10.0.0.2", now=2.0)[0] is True


def test_enforce_rate_limit_raises_429():
    from fastapi import HTTPException
    limiter = get_rate_limiter()
    limiter.reset()
    limiter.max_requests = 1
    req = SimpleNamespace(client=SimpleNamespace(host="9.9.9.9"))
    asyncio.run(enforce_rate_limit(req))
    try:
        asyncio.run(enforce_rate_limit(req))
        raise AssertionError("Expected HTTPException 429")
    except HTTPException as exc:
        assert exc.status_code == 429
        assert "Retry-After" in exc.headers
    finally:
        limiter.reset()
