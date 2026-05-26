"""Tests for AsyncApiClient.guarded_mutation (async) — ADR-056."""

from unittest.mock import AsyncMock, patch

import fakeredis
import pytest

from aethon.circuit_breaker import (
    AsyncApiClient,
    CircuitBreaker,
    CircuitOpenError,
    HandshakeError,
    Mutated,
    Skipped,
)


class _AsyncClient(AsyncApiClient):
    pass


def _cb(threshold=3, window=60, cooldown=30) -> CircuitBreaker:
    return CircuitBreaker(
        fakeredis.FakeRedis(), "async-guard-test",
        failure_threshold=threshold, window_seconds=window,
        cooldown_seconds=cooldown, dependency="test",
    )


@pytest.mark.asyncio
async def test_skipped_when_precondition_fails():
    c = _AsyncClient()
    read = AsyncMock(return_value={"state": "merged"})
    mutate = AsyncMock()

    result = await c.guarded_mutation(
        read=read,
        precondition=lambda s: s["state"] == "opened",
        mutate=mutate,
        postcondition=lambda s: s["state"] == "merged",
        context="merge MR !1",
    )

    assert isinstance(result, Skipped)
    assert result.state == {"state": "merged"}
    mutate.assert_not_called()
    read.assert_called_once()


@pytest.mark.asyncio
async def test_mutated_on_success():
    c = _AsyncClient()
    states = iter([{"state": "opened"}, {"state": "merged"}])

    async def _read():
        return next(states)

    mutate = AsyncMock()

    result = await c.guarded_mutation(
        read=_read,
        precondition=lambda s: s["state"] == "opened",
        mutate=mutate,
        postcondition=lambda s: s["state"] == "merged",
        context="merge MR !1",
    )

    assert isinstance(result, Mutated)
    assert result.attempts == 1
    mutate.assert_called_once()


@pytest.mark.asyncio
async def test_handshake_error_on_postcondition_failure():
    c = _AsyncClient()
    states = iter([{"state": "opened"}])

    async def _read():
        return next(states, {"state": "opened"})

    mutate = AsyncMock()

    with patch("asyncio.sleep", new_callable=AsyncMock):
        with pytest.raises(HandshakeError):
            await c.guarded_mutation(
                read=_read,
                precondition=lambda s: s["state"] == "opened",
                mutate=mutate,
                postcondition=lambda s: s["state"] == "merged",
                context="merge MR !1",
                retries=2,
                backoff=0.0,
            )

    mutate.assert_called_once()


@pytest.mark.asyncio
async def test_circuit_open_raises():
    cb = _cb(threshold=2)
    cb.record_failure()
    cb.record_failure()

    c = _AsyncClient(circuit_breaker=cb)
    read = AsyncMock(return_value={"state": "opened"})
    mutate = AsyncMock()

    with pytest.raises(CircuitOpenError):
        await c.guarded_mutation(
            read=read,
            precondition=lambda s: s["state"] == "opened",
            mutate=mutate,
            postcondition=lambda s: s["state"] == "merged",
            context="merge MR !1",
        )

    read.assert_called_once()  # precondition read
    mutate.assert_not_called()


@pytest.mark.asyncio
async def test_mutated_records_circuit_success():
    r = fakeredis.FakeRedis()
    cb = CircuitBreaker(
        r, "async-guard-ok", failure_threshold=3,
        window_seconds=60, cooldown_seconds=30,
    )
    c = _AsyncClient(circuit_breaker=cb)
    states = iter([{"state": "opened"}, {"state": "merged"}])

    async def _read():
        return next(states)

    mutate = AsyncMock()

    result = await c.guarded_mutation(
        read=_read,
        precondition=lambda s: s["state"] == "opened",
        mutate=mutate,
        postcondition=lambda s: s["state"] == "merged",
        context="merge MR !1",
    )

    assert isinstance(result, Mutated)
    assert int(r.get("cb:async-guard-ok:failures") or 0) == 0


@pytest.mark.asyncio
async def test_skipped_does_not_touch_circuit():
    r = fakeredis.FakeRedis()
    cb = CircuitBreaker(
        r, "async-guard-skip", failure_threshold=3,
        window_seconds=60, cooldown_seconds=30,
    )
    c = _AsyncClient(circuit_breaker=cb)
    read = AsyncMock(return_value={"state": "merged"})
    mutate = AsyncMock()

    result = await c.guarded_mutation(
        read=read,
        precondition=lambda s: s["state"] == "opened",
        mutate=mutate,
        postcondition=lambda s: s["state"] == "merged",
        context="merge MR !1",
    )

    assert isinstance(result, Skipped)
    assert r.get("cb:async-guard-skip:failures") is None
