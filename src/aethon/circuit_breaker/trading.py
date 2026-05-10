from __future__ import annotations

from typing import Any

from .base import ApiClient
from .circuit_breaker import CircuitBreaker

# Trading API defaults — tight backoff for latency-sensitive paths
_TRADING_RETRIES = 5
_TRADING_BACKOFF = 0.1  # 100ms base; max wait ~1s for order submit


class TradingApiClient(ApiClient):
    """ApiClient subclass with tight defaults for latency-sensitive trading paths.

    Overrides retry count and backoff to match trading execution requirements.
    Position close and order submit use separate circuit breakers so a close
    failure does not block new order submission.

    Args:
        redis_client: Redis instance for circuit breaker state storage.
    """

    def __init__(self, redis_client: Any) -> None:
        super().__init__(circuit_breaker=None)
        self._close_cb = CircuitBreaker(
            redis_client, "trading:close",
            failure_threshold=2, window_seconds=10.0, cooldown_seconds=5.0,
            dependency="trading-broker-close",
        )
        self._order_cb = CircuitBreaker(
            redis_client, "trading:order",
            failure_threshold=3, window_seconds=10.0, cooldown_seconds=5.0,
            dependency="trading-broker-order",
        )

    def _mutate_and_verify_close(self, mutate, read, expected, context):
        """Handshake for position close — tightest circuit breaker (2 failures / 10s)."""
        self._circuit = self._close_cb
        return self._mutate_and_verify(
            mutate, read, expected, context,
            retries=_TRADING_RETRIES, backoff=_TRADING_BACKOFF,
        )

    def _mutate_and_verify_order(self, mutate, read, expected, context):
        """Handshake for order submit — fast fill confirmation."""
        self._circuit = self._order_cb
        return self._mutate_and_verify(
            mutate, read, expected, context,
            retries=_TRADING_RETRIES, backoff=_TRADING_BACKOFF,
        )
