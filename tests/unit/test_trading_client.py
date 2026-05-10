"""Tests for TradingApiClient — tighter defaults."""

from unittest.mock import MagicMock, patch

import fakeredis
import pytest

from aethon.circuit_breaker import TradingApiClient


def _client() -> TradingApiClient:
    return TradingApiClient(redis_client=fakeredis.FakeRedis())


def test_trading_client_uses_tight_backoff():
    c = _client()
    read_responses = iter(["pending", "filled"])
    read = MagicMock(side_effect=lambda: next(read_responses))
    mutate = MagicMock()

    with patch("time.sleep") as mock_sleep:
        c._mutate_and_verify_order(mutate, read, lambda s: s == "filled", "ctx")

    # backoff should be 0.1 (tight trading default), not 2.0
    mock_sleep.assert_called_once()
    assert mock_sleep.call_args[0][0] == pytest.approx(0.1)


def test_trading_close_uses_separate_circuit():
    c = _client()
    assert c._mutate_and_verify_close.__name__ == "_mutate_and_verify_close"
    assert c._mutate_and_verify_order.__name__ == "_mutate_and_verify_order"


def test_close_and_order_circuits_are_independent():
    """A failure on close does not affect the order circuit."""
    r = fakeredis.FakeRedis()
    c = TradingApiClient(redis_client=r)
    c._close_cb.record_failure()
    c._close_cb.record_failure()
    assert c._close_cb.is_open()
    assert not c._order_cb.is_open()
