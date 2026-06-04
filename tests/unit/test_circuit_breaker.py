"""Tests for Redis-backed CircuitBreaker state machine (ARCH-44-D)."""

import pytest
import fakeredis

from aethon.circuit_breaker import ApiClient, CircuitBreaker, CircuitOpenError, HandshakeError


def _redis():
    return fakeredis.FakeRedis()


def _cb(r=None, threshold=3, window=60, cooldown=30) -> CircuitBreaker:
    return CircuitBreaker(
        r or _redis(),
        key="test-dep",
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


def test_circuit_closed_after_cooldown_expiry():
    """After cooldown key expires, circuit returns to closed (replaces half-open test)."""
    r = fakeredis.FakeRedis()
    cb = _cb(r=r, threshold=2, cooldown=1)
    cb.record_failure()
    cb.record_failure()
    assert cb.is_open()
    # Simulate TTL expiry by deleting the opened key directly
    r.delete("cb:test-dep:opened")
    assert not cb.is_open()
    assert cb.state == "closed"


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
    r = fakeredis.FakeRedis()
    cb = _cb(r=r, threshold=5)
    c = _ConcreteClient(circuit_breaker=cb)
    mutate = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock()
    read = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock(return_value="pending")

    from unittest.mock import patch
    with patch("time.sleep"):
        with pytest.raises(HandshakeError):
            c._mutate_and_verify(mutate, read, lambda s: False, "ctx", retries=1, backoff=0.0)

    assert int(r.get("cb:test-dep:failures") or 0) == 1


def test_circuit_records_success_on_ok():
    r = fakeredis.FakeRedis()
    cb = _cb(r=r, threshold=2)
    cb.record_failure()
    assert int(r.get("cb:test-dep:failures") or 0) == 1

    c = _ConcreteClient(circuit_breaker=cb)
    mutate = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock()
    read = __import__("unittest.mock", fromlist=["MagicMock"]).MagicMock(return_value="ok")

    c._mutate_and_verify(mutate, read, lambda s: s == "ok", "ctx")
    assert cb.state == "closed"
    assert not r.exists("cb:test-dep:failures")


def test_failures_share_state_across_instances():
    """Two CircuitBreaker instances with same Redis + key share state."""
    r = fakeredis.FakeRedis()
    cb1 = CircuitBreaker(r, "shared", failure_threshold=2, window_seconds=60, cooldown_seconds=30)
    cb2 = CircuitBreaker(r, "shared", failure_threshold=2, window_seconds=60, cooldown_seconds=30)
    cb1.record_failure()
    cb1.record_failure()
    assert cb2.is_open()


def test_different_keys_are_independent():
    """Two circuits with different keys are isolated."""
    r = fakeredis.FakeRedis()
    cb_a = CircuitBreaker(r, "a", failure_threshold=2, window_seconds=60, cooldown_seconds=30)
    cb_b = CircuitBreaker(r, "b", failure_threshold=2, window_seconds=60, cooldown_seconds=30)
    cb_a.record_failure()
    cb_a.record_failure()
    assert cb_a.is_open()
    assert not cb_b.is_open()


def test_circuit_breaker_raises_on_none_redis():
    """CircuitBreaker raises ValueError immediately when redis_client is None."""
    with pytest.raises(ValueError, match="CircuitBreaker requires a Redis client"):
        CircuitBreaker(
            None,
            key="test",
            failure_threshold=3,
            window_seconds=60,
            cooldown_seconds=30,
        )


# --- Lua-script atomicity tests (GAP-1 fix) ---


def test_ttl_set_on_first_failure():
    """First failure sets TTL on the failures key."""
    r = fakeredis.FakeRedis()
    cb = _cb(r=r, window=120)
    cb.record_failure()
    ttl = r.ttl("cb:test-dep:failures")
    assert ttl > 0
    assert ttl <= 120


def test_ttl_preserved_on_subsequent_failures():
    """Subsequent failures within the window do not reset TTL."""
    r = fakeredis.FakeRedis()
    cb = _cb(r=r, threshold=5, window=200)
    cb.record_failure()
    ttl_after_first = r.ttl("cb:test-dep:failures")
    cb.record_failure()
    cb.record_failure()
    ttl_after_third = r.ttl("cb:test-dep:failures")
    # TTL should not have been reset — it must be <= the first TTL
    assert ttl_after_third <= ttl_after_first


def test_lua_opens_circuit_at_threshold():
    """Lua script atomically opens the circuit when threshold is reached."""
    r = fakeredis.FakeRedis()
    cb = _cb(r=r, threshold=2, cooldown=60)
    cb.record_failure()
    assert not cb.is_open()
    cb.record_failure()
    assert cb.is_open()
    cooldown_ttl = r.ttl("cb:test-dep:opened")
    assert cooldown_ttl > 0
    assert cooldown_ttl <= 60


# --- Half-open recovery test (GAP-7) ---


def test_half_open_recovery_clears_failure_counter():
    """After cooldown expiry (half-open), a successful call clears the failure counter."""
    r = fakeredis.FakeRedis()
    cb = _cb(r=r, threshold=2, cooldown=1)
    cb.record_failure()
    cb.record_failure()
    assert cb.is_open()
    assert r.exists("cb:test-dep:failures")

    # Simulate cooldown expiry — delete the opened key (TTL expired)
    r.delete("cb:test-dep:opened")
    assert not cb.is_open()

    # First successful call after half-open should clear failure counter
    cb.record_success()
    assert not r.exists("cb:test-dep:failures")
    assert not r.exists("cb:test-dep:opened")
    assert cb.state == "closed"
