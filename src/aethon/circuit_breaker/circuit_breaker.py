"""Redis-backed circuit breaker — replaces in-memory time-window state (ARCH-44-D).

State is stored in Redis using two keys per circuit:
  cb:{key}:failures — INCR counter; expires after window_seconds (sliding window via TTL)
  cb:{key}:opened   — presence key; expires after cooldown_seconds (auto-resets to CLOSED)

No in-memory mutable state. State survives process restarts. Multiple processes
sharing a Redis instance share circuit state automatically.
"""
from __future__ import annotations

from typing import Any


class CircuitBreaker:
    """CLOSED → OPEN → CLOSED state machine backed by Redis counters.

    CLOSED:  all calls allowed; failures counted in a Redis key with TTL.
    OPEN:    calls rejected immediately (CircuitOpenError); key expires → CLOSED.

    Note: half-open probing is handled implicitly — the first call after
    cooldown expiry proceeds normally (the opened key has expired).

    Args:
        redis_client:      redis.Redis or fakeredis.FakeRedis instance.
        key:               unique circuit identifier (e.g. "gitlab", "trading:close").
        failure_threshold: number of failures within window_seconds to open.
        window_seconds:    sliding window for failure counting (Redis TTL on counter).
        cooldown_seconds:  how long to stay OPEN before allowing calls again.
        dependency:        name for error messages (e.g. "gitlab", "broker").
    """

    def __init__(
        self,
        redis_client: Any,
        key: str,
        failure_threshold: int,
        window_seconds: float,
        cooldown_seconds: float,
        dependency: str = "dependency",
    ) -> None:
        if redis_client is None:
            raise ValueError(
                "CircuitBreaker requires a Redis client — "
                "set REDIS_URL or disable circuit breaking explicitly"
            )
        self._redis = redis_client
        self._failures_key = f"cb:{key}:failures"
        self._opened_key = f"cb:{key}:opened"
        self._threshold = failure_threshold
        self._window = max(1, int(window_seconds))
        self._cooldown = max(1, int(cooldown_seconds))
        self._dependency = dependency

    def is_open(self) -> bool:
        """Return True if calls should be rejected (circuit is OPEN)."""
        return bool(self._redis.exists(self._opened_key))

    def record_success(self) -> None:
        """Call after a successful mutation+verify cycle."""
        self._redis.delete(self._failures_key, self._opened_key)

    def record_failure(self) -> None:
        """Call after HandshakeError. Opens circuit if threshold exceeded."""
        count = self._redis.incr(self._failures_key)
        if count == 1:
            self._redis.expire(self._failures_key, self._window)
        if count >= self._threshold:
            self._redis.set(self._opened_key, "1", ex=self._cooldown)

    @property
    def state(self) -> str:
        return "open" if self.is_open() else "closed"

    @property
    def dependency(self) -> str:
        return self._dependency
