"""Tests for TradingApiClient — facade with two circuit-breaker paths."""

from unittest.mock import MagicMock, patch

import fakeredis
import pytest

from aethon.circuit_breaker import TradingApiClient
from aethon.circuit_breaker.base import ApiClient
from aethon.circuit_breaker.exceptions import CircuitOpenError


def _client() -> TradingApiClient:
    return TradingApiClient(redis_client=fakeredis.FakeRedis())


def test_trading_client_is_not_api_client():
    """D2a: TradingApiClient is a facade, not a subclass."""
    c = _client()
    assert not isinstance(c, ApiClient)


def test_internal_paths_are_api_clients():
    """Each _TradingPath is a real ApiClient with its own circuit."""
    c = _client()
    assert isinstance(c._close_client, ApiClient)
    assert isinstance(c._order_client, ApiClient)


def test_each_path_has_own_circuit():
    """Close and order paths have distinct circuit breakers."""
    c = _client()
    assert c._close_client._circuit is c._close_cb
    assert c._order_client._circuit is c._order_cb
    assert c._close_cb is not c._order_cb


def test_trading_close_uses_tight_backoff():
    c = _client()
    read_responses = iter(["open", "closed"])
    read = MagicMock(side_effect=lambda: next(read_responses))
    mutate = MagicMock()

    with patch("time.sleep") as mock_sleep:
        c._mutate_and_verify_close(mutate, read, lambda s: s == "closed", "close-pos")

    mock_sleep.assert_called_once()
    assert mock_sleep.call_args[0][0] == pytest.approx(0.1)


def test_trading_order_uses_tight_backoff():
    c = _client()
    read_responses = iter(["pending", "filled"])
    read = MagicMock(side_effect=lambda: next(read_responses))
    mutate = MagicMock()

    with patch("time.sleep") as mock_sleep:
        c._mutate_and_verify_order(mutate, read, lambda s: s == "filled", "submit-order")

    mock_sleep.assert_called_once()
    assert mock_sleep.call_args[0][0] == pytest.approx(0.1)


def test_close_and_order_circuits_are_independent():
    """A failure on close does not affect the order circuit."""
    r = fakeredis.FakeRedis()
    c = TradingApiClient(redis_client=r)
    c._close_cb.record_failure()
    c._close_cb.record_failure()
    assert c._close_cb.is_open()
    assert not c._order_cb.is_open()


def test_close_circuit_open_raises():
    """When close circuit is open, _mutate_and_verify_close raises."""
    r = fakeredis.FakeRedis()
    c = TradingApiClient(redis_client=r)
    c._close_cb.record_failure()
    c._close_cb.record_failure()

    with pytest.raises(CircuitOpenError, match="trading-broker-close"):
        c._mutate_and_verify_close(MagicMock(), MagicMock(), lambda s: True, "ctx")


def test_order_circuit_open_does_not_block_close():
    """When order circuit is open, close path still works."""
    r = fakeredis.FakeRedis()
    c = TradingApiClient(redis_client=r)
    # Open the order circuit (threshold=3)
    for _ in range(3):
        c._order_cb.record_failure()
    assert c._order_cb.is_open()

    # Close path should still work
    read = MagicMock(return_value="closed")
    mutate = MagicMock()
    c._mutate_and_verify_close(mutate, read, lambda s: s == "closed", "ctx")
    mutate.assert_called_once()


def test_guarded_mutation_close_uses_close_circuit():
    """guarded_mutation_close routes through the close circuit breaker."""
    r = fakeredis.FakeRedis()
    c = TradingApiClient(redis_client=r)
    # Open close circuit
    c._close_cb.record_failure()
    c._close_cb.record_failure()

    with pytest.raises(CircuitOpenError, match="trading-broker-close"):
        c.guarded_mutation_close(
            read=MagicMock(return_value="open"),
            precondition=lambda s: s == "open",
            mutate=MagicMock(),
            postcondition=lambda s: s == "closed",
            context="close-position",
        )


def test_guarded_mutation_order_uses_order_circuit():
    """guarded_mutation_order routes through the order circuit breaker."""
    r = fakeredis.FakeRedis()
    c = TradingApiClient(redis_client=r)
    # Open order circuit (threshold=3)
    for _ in range(3):
        c._order_cb.record_failure()

    with pytest.raises(CircuitOpenError, match="trading-broker-order"):
        c.guarded_mutation_order(
            read=MagicMock(return_value="idle"),
            precondition=lambda s: s == "idle",
            mutate=MagicMock(),
            postcondition=lambda s: s == "filled",
            context="submit-order",
        )


def test_success_records_on_correct_circuit():
    """After successful close, close circuit records success (not order)."""
    r = fakeredis.FakeRedis()
    c = TradingApiClient(redis_client=r)
    # Add a failure to close circuit so we can verify it gets cleared
    c._close_cb.record_failure()
    assert r.exists("cb:trading:close:failures")

    read = MagicMock(return_value="closed")
    mutate = MagicMock()
    c._mutate_and_verify_close(mutate, read, lambda s: s == "closed", "ctx")

    # Success should have cleared close failures
    assert not r.exists("cb:trading:close:failures")
