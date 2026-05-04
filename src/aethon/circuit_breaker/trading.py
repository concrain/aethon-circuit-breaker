from .base import ApiClient
from .circuit_breaker import CircuitBreaker

# Trading API defaults — tight backoff for latency-sensitive paths
_TRADING_RETRIES = 5
_TRADING_BACKOFF = 0.1  # 100ms base; max wait ~1s for order submit

# Trading circuit breaker thresholds — fast open, fast recovery
_TRADING_CLOSE_CB = CircuitBreaker(
    failure_threshold=2,
    window_seconds=10.0,
    cooldown_seconds=5.0,
    dependency="trading-broker-close",
)

_TRADING_ORDER_CB = CircuitBreaker(
    failure_threshold=3,
    window_seconds=10.0,
    cooldown_seconds=5.0,
    dependency="trading-broker-order",
)


class TradingApiClient(ApiClient):
    """ApiClient subclass with tight defaults for latency-sensitive trading paths.

    Overrides retry count and backoff to match trading execution requirements.
    Position close and order submit use separate circuit breakers so a close
    failure does not block new order submission.
    """

    def __init__(self) -> None:
        super().__init__(circuit_breaker=None)  # CB passed per-call via subclass methods

    def _mutate_and_verify_close(self, mutate, read, expected, context):
        """Handshake for position close — tightest circuit breaker (2 failures / 10s)."""
        self._circuit = _TRADING_CLOSE_CB
        return self._mutate_and_verify(
            mutate, read, expected, context,
            retries=_TRADING_RETRIES,
            backoff=_TRADING_BACKOFF,
        )

    def _mutate_and_verify_order(self, mutate, read, expected, context):
        """Handshake for order submit — fast fill confirmation."""
        self._circuit = _TRADING_ORDER_CB
        return self._mutate_and_verify(
            mutate, read, expected, context,
            retries=_TRADING_RETRIES,
            backoff=_TRADING_BACKOFF,
        )
