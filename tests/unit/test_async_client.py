"""Tests for AsyncApiClient — asyncio-native handshake."""

from unittest.mock import AsyncMock, patch

import fakeredis
import pytest

from aethon.circuit_breaker import AsyncApiClient, CircuitBreaker, CircuitOpenError, HandshakeError


class _AsyncClient(AsyncApiClient):
    pass


def _cb(threshold=3, window=60, cooldown=30) -> CircuitBreaker:
    return CircuitBreaker(
        fakeredis.FakeRedis(), "async-test",
        failure_threshold=threshold, window_seconds=window, cooldown_seconds=cooldown,
        dependency="test",
    )


def _client(cb=None) -> _AsyncClient:
    return _AsyncClient(circuit_breaker=cb)


@pytest.mark.asyncio
async def test_async_verify_succeeds_first_attempt():
    read = AsyncMock(return_value="ok")
    c = _client()
    attempts = await c._verify(read, lambda s: s == "ok", "ctx")
    assert attempts == 1


@pytest.mark.asyncio
async def test_async_verify_retries_with_sleep():
    responses = iter(["pending", "ok"])

    async def _read():
        return next(responses)

    c = _client()
    with patch("asyncio.sleep", new_callable=AsyncMock) as mock_sleep:
        attempts = await c._verify(_read, lambda s: s == "ok", "ctx", retries=3, backoff=1.0)
    assert attempts == 2
    mock_sleep.assert_called_once_with(1.0)


@pytest.mark.asyncio
async def test_async_verify_raises_after_exhaustion():
    read = AsyncMock(return_value="pending")
    c = _client()
    with patch("asyncio.sleep", new_callable=AsyncMock):
        with pytest.raises(HandshakeError):
            await c._verify(read, lambda s: False, "ctx", retries=2, backoff=0.0)
    assert read.call_count == 2


@pytest.mark.asyncio
async def test_async_mutate_and_verify_calls_mutate():
    mutate = AsyncMock()
    read = AsyncMock(return_value="confirmed")
    c = _client()
    await c._mutate_and_verify(mutate, read, lambda s: s == "confirmed", "ctx")
    mutate.assert_called_once()
    read.assert_called_once()


@pytest.mark.asyncio
async def test_async_circuit_open_raises_immediately():
    cb = _cb(threshold=2)
    cb.record_failure()
    cb.record_failure()

    c = _client(cb=cb)
    mutate = AsyncMock()
    read = AsyncMock(return_value="ok")

    with pytest.raises(CircuitOpenError):
        await c._mutate_and_verify(mutate, read, lambda s: True, "ctx")
    mutate.assert_not_called()


@pytest.mark.asyncio
async def test_async_records_failure_on_handshake_error():
    r = fakeredis.FakeRedis()
    cb = CircuitBreaker(r, "async-fail-test", failure_threshold=3, window_seconds=60, cooldown_seconds=30)
    c = _client(cb=cb)
    mutate = AsyncMock()
    read = AsyncMock(return_value="pending")

    with patch("asyncio.sleep", new_callable=AsyncMock):
        with pytest.raises(HandshakeError):
            await c._mutate_and_verify(mutate, read, lambda s: False, "ctx", retries=1, backoff=0.0)

    assert int(r.get("cb:async-fail-test:failures") or 0) == 1


@pytest.mark.asyncio
async def test_async_non_handshake_exception_records_failure_and_reraises():
    """GAP-5: any exception from mutate() must call record_failure()."""
    from unittest.mock import MagicMock

    cb = MagicMock()
    cb.is_open.return_value = False
    c = _AsyncClient(circuit_breaker=cb)
    mutate = AsyncMock(side_effect=ConnectionError("refused"))
    read = AsyncMock(return_value="ok")

    with pytest.raises(ConnectionError, match="refused"):
        await c._mutate_and_verify(mutate, read, lambda s: True, "ctx")

    cb.record_failure.assert_called_once()
    cb.record_success.assert_not_called()
