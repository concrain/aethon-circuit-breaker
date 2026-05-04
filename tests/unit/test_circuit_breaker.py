"""Tests for CircuitBreaker state machine."""

from unittest.mock import patch

import pytest

from aethon.circuit_breaker import ApiClient, CircuitBreaker, CircuitOpenError, HandshakeError


def _cb(threshold=3, window=60.0, cooldown=30.0) -> CircuitBreaker:
    return CircuitBreaker(
        failure_threshold=threshold,
        window_seconds=window,
        cooldown_seconds=cooldown,
        dependency="test-dep",
    )


class _ConcreteClient(ApiClient):
    pass


def test_circuit_starts_closed():
    cb = _cb()
    assert cb.state == "closed"
    assert not cb.is_open()


def test_circuit_opens_after_threshold():
    cb = _cb(threshold=3)
    cb.record_failure()
    cb.record_failure()
    assert cb.state == "closed"
    cb.record_failure()
    assert cb.state == "open"
    assert cb.is_open()


def test_circuit_closed_after_success():
    cb = _cb(threshold=2)
    cb.record_failure()
    cb.record_failure()
    assert cb.is_open()
    cb.record_success()
    assert cb.state == "closed"
    assert not cb.is_open()


def test_circuit_half_open_after_cooldown():
    cb = _cb(threshold=2, cooldown=5.0)
    cb.record_failure()
    cb.record_failure()
    assert cb.is_open()
    # Simulate cooldown elapsed
    with patch("time.monotonic", return_value=cb._opened_at + 6.0):
        assert not cb.is_open()
        assert cb.state == "half_open"


def test_circuit_open_raises_immediately():
    cb = _cb(threshold=2)
    cb.record_failure()
    cb.record_failure()

    c = _ConcreteClient(circuit_breaker=cb)
    mutate = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock()
    read = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock(return_value="ok")

    with pytest.raises(CircuitOpenError):
        c._mutate_and_verify(mutate, read, lambda s: True, "ctx")
    mutate.assert_not_called()
    read.assert_not_called()


def test_circuit_records_failure_on_handshake_error():
    cb = _cb(threshold=2)
    c = _ConcreteClient(circuit_breaker=cb)
    mutate = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock()
    read = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock(return_value="pending")

    from unittest.mock import patch
    with patch("time.sleep"):
        with pytest.raises(HandshakeError):
            c._mutate_and_verify(mutate, read, lambda s: False, "ctx", retries=1, backoff=0.0)

    assert len(cb._failure_times) == 1


def test_circuit_records_success_on_ok():
    cb = _cb(threshold=2)
    cb.record_failure()
    assert len(cb._failure_times) == 1

    c = _ConcreteClient(circuit_breaker=cb)
    mutate = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock()
    read = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock(return_value="ok")

    c._mutate_and_verify(mutate, read, lambda s: s == "ok", "ctx")
    assert cb.state == "closed"
    assert len(cb._failure_times) == 0


def test_failures_outside_window_do_not_count():
    import time
    cb = _cb(threshold=2, window=5.0)

    # Record a failure in the "past"
    cb._failure_times = [time.monotonic() - 10.0]  # outside 5s window

    # One more failure — below threshold
    cb.record_failure()
    assert cb.state == "closed"
