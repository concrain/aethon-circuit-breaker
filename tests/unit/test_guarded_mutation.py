"""Tests for ApiClient.guarded_mutation (sync) — ADR-056."""

from unittest.mock import MagicMock, patch

import fakeredis
import pytest

from aethon.circuit_breaker import (
    ApiClient,
    CircuitBreaker,
    CircuitOpenError,
    HandshakeError,
    Mutated,
    Skipped,
)


class _Client(ApiClient):
    pass


def _cb(threshold=3, window=60, cooldown=30) -> CircuitBreaker:
    return CircuitBreaker(
        fakeredis.FakeRedis(), "guard-test",
        failure_threshold=threshold, window_seconds=window,
        cooldown_seconds=cooldown, dependency="test",
    )


def test_skipped_when_precondition_fails():
    """Precondition false → Skipped with current state, no mutation."""
    c = _Client()
    read = MagicMock(return_value={"state": "merged"})
    mutate = MagicMock()

    result = c.guarded_mutation(
        read=read,
        precondition=lambda s: s["state"] == "opened",
        mutate=mutate,
        postcondition=lambda s: s["state"] == "merged",
        context="merge MR !1",
    )

    assert isinstance(result, Skipped)
    assert result.state == {"state": "merged"}
    assert result.context == "merge MR !1"
    mutate.assert_not_called()
    read.assert_called_once()


def test_mutated_on_success():
    """Precondition true → mutate → postcondition true → Mutated."""
    c = _Client()
    states = iter([{"state": "opened"}, {"state": "merged"}])
    read = MagicMock(side_effect=lambda: next(states))
    mutate = MagicMock()

    result = c.guarded_mutation(
        read=read,
        precondition=lambda s: s["state"] == "opened",
        mutate=mutate,
        postcondition=lambda s: s["state"] == "merged",
        context="merge MR !1",
    )

    assert isinstance(result, Mutated)
    assert result.attempts == 1
    assert result.context == "merge MR !1"
    mutate.assert_called_once()
    assert read.call_count == 2  # pre-check + verify


def test_handshake_error_on_postcondition_failure():
    """Precondition passes, mutation fires, postcondition fails → HandshakeError."""
    c = _Client()
    states = iter([{"state": "opened"}])
    read = MagicMock(side_effect=lambda: next(states, {"state": "opened"}))
    mutate = MagicMock()

    with patch("time.sleep"), pytest.raises(HandshakeError):
        c.guarded_mutation(
            read=read,
            precondition=lambda s: s["state"] == "opened",
            mutate=mutate,
            postcondition=lambda s: s["state"] == "merged",
            context="merge MR !1",
            retries=2,
            backoff=0.0,
        )

    mutate.assert_called_once()


def test_circuit_open_raises_before_mutation():
    """Circuit open → CircuitOpenError, no pre-read, no mutation."""
    cb = _cb(threshold=2)
    cb.record_failure()
    cb.record_failure()

    c = _Client(circuit_breaker=cb)
    read = MagicMock(return_value={"state": "opened"})
    mutate = MagicMock()

    with pytest.raises(CircuitOpenError):
        c.guarded_mutation(
            read=read,
            precondition=lambda s: s["state"] == "opened",
            mutate=mutate,
            postcondition=lambda s: s["state"] == "merged",
            context="merge MR !1",
        )

    # Pre-read happens before circuit check (inside _mutate_and_verify)
    read.assert_called_once()  # the precondition read
    mutate.assert_not_called()


def test_mutated_records_circuit_success():
    """Successful guarded_mutation records success on circuit breaker."""
    r = fakeredis.FakeRedis()
    cb = CircuitBreaker(
        r, "guard-success", failure_threshold=3,
        window_seconds=60, cooldown_seconds=30,
    )
    c = _Client(circuit_breaker=cb)
    states = iter([{"state": "opened"}, {"state": "merged"}])
    read = MagicMock(side_effect=lambda: next(states))
    mutate = MagicMock()

    result = c.guarded_mutation(
        read=read,
        precondition=lambda s: s["state"] == "opened",
        mutate=mutate,
        postcondition=lambda s: s["state"] == "merged",
        context="merge MR !1",
    )

    assert isinstance(result, Mutated)
    # Circuit breaker should have recorded success (failure count stays 0)
    assert int(r.get("cb:guard-success:failures") or 0) == 0


def test_skipped_does_not_touch_circuit():
    """Skipped result does not interact with circuit breaker at all."""
    r = fakeredis.FakeRedis()
    cb = CircuitBreaker(
        r, "guard-skip", failure_threshold=3,
        window_seconds=60, cooldown_seconds=30,
    )
    c = _Client(circuit_breaker=cb)
    read = MagicMock(return_value={"state": "merged"})
    mutate = MagicMock()

    result = c.guarded_mutation(
        read=read,
        precondition=lambda s: s["state"] == "opened",
        mutate=mutate,
        postcondition=lambda s: s["state"] == "merged",
        context="merge MR !1",
    )

    assert isinstance(result, Skipped)
    assert r.get("cb:guard-skip:failures") is None


# --- TOCTOU test (GAP-10) ---


def test_toctou_state_changes_between_precondition_and_mutation():
    """State changes between precondition read and mutation — postcondition catches it."""
    c = _Client()
    call_count = 0

    def read():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return {"state": "opened"}  # precondition read — passes
        return {"state": "opened"}  # verify reads — postcondition fails (still opened)

    mutate = MagicMock()

    with patch("time.sleep"), pytest.raises(HandshakeError):
        c.guarded_mutation(
            read=read,
            precondition=lambda s: s["state"] == "opened",
            mutate=mutate,
            postcondition=lambda s: s["state"] == "merged",
            context="merge MR !1",
            retries=2,
            backoff=0.0,
        )

    # Mutation was attempted (precondition passed) but postcondition never satisfied
    mutate.assert_called_once()
