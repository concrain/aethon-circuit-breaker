from __future__ import annotations

from typing import Any

from .base import ApiClient
from .circuit_breaker import CircuitBreaker

# Trading API defaults — tight backoff for latency-sensitive paths
_TRADING_RETRIES = 5
_TRADING_BACKOFF = 0.1  # 100ms base; max wait ~1s for order submit


class _TradingPath(ApiClient):
    """Minimal concrete ApiClient for a single trading circuit."""


class TradingApiClient:
    """Facade — holds two ApiClient instances, one per circuit.

    Position close and order submit use separate circuit breakers so a close
    failure does not block new order submission. Each path delegates to its
    own _TradingPath(ApiClient) with the correct circuit breaker wired at
    construction — no self._circuit mutation.

    Args:
        redis_client: Redis instance for circuit breaker state storage.
    """

    def __init__(self, redis_client: Any) -> None:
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
        self._close_client = _TradingPath(circuit_breaker=self._close_cb)
        self._order_client = _TradingPath(circuit_breaker=self._order_cb)

    def _mutate_and_verify_close(self, mutate, read, expected, context):
        """Handshake for position close — tightest circuit breaker (2 failures / 10s)."""
        return self._close_client._mutate_and_verify(
            mutate, read, expected, context,
            retries=_TRADING_RETRIES, backoff=_TRADING_BACKOFF,
        )

    def _mutate_and_verify_order(self, mutate, read, expected, context):
        """Handshake for order submit — fast fill confirmation."""
        return self._order_client._mutate_and_verify(
            mutate, read, expected, context,
            retries=_TRADING_RETRIES, backoff=_TRADING_BACKOFF,
        )

    def guarded_mutation_close(self, read, precondition, mutate, postcondition, context):
        """§25 guarded handshake for position close path."""
        return self._close_client.guarded_mutation(
            read, precondition, mutate, postcondition, context,
            retries=_TRADING_RETRIES, backoff=_TRADING_BACKOFF,
        )

    def guarded_mutation_order(self, read, precondition, mutate, postcondition, context):
        """§25 guarded handshake for order submit path."""
        return self._order_client.guarded_mutation(
            read, precondition, mutate, postcondition, context,
            retries=_TRADING_RETRIES, backoff=_TRADING_BACKOFF,
        )
