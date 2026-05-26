from __future__ import annotations

import asyncio
from abc import ABC
from collections.abc import Callable, Coroutine
from typing import TypeVar

from .circuit_breaker import CircuitBreaker
from .exceptions import CircuitOpenError, HandshakeError
from .results import GuardedResult, Mutated, Skipped

T = TypeVar("T")

_DEFAULT_RETRIES = 3
_DEFAULT_BACKOFF = 2.0


class AsyncApiClient(ABC):
    """Async variant of ApiClient for services running an asyncio event loop.

    Identical contract to ApiClient but uses asyncio.sleep so the event loop
    is not blocked during retry backoff. Use this in FastAPI, aio_pika, and
    any other async service.

    Mutate callables must be async (coroutine functions).
    Read callables must be async (coroutine functions).
    """

    def __init__(self, circuit_breaker: CircuitBreaker | None = None) -> None:
        self._circuit = circuit_breaker

    async def _verify(
        self,
        read: Callable[[], Coroutine[None, None, T]],
        expected: Callable[[T], bool],
        context: str,
        retries: int = _DEFAULT_RETRIES,
        backoff: float = _DEFAULT_BACKOFF,
    ) -> int:
        """Async read-back loop with linear backoff.

        Returns the number of attempts made on success.
        Raises HandshakeError when retries are exhausted.
        """
        for attempt in range(retries):
            state = await read()
            if expected(state):
                return attempt + 1
            if attempt < retries - 1:
                await asyncio.sleep(backoff * (attempt + 1))
        raise HandshakeError(
            f"Handshake failed after {retries} attempts: {context}"
        )

    async def _mutate_and_verify(
        self,
        mutate: Callable[[], Coroutine[None, None, None]],
        read: Callable[[], Coroutine[None, None, T]],
        expected: Callable[[T], bool],
        context: str,
        retries: int = _DEFAULT_RETRIES,
        backoff: float = _DEFAULT_BACKOFF,
    ) -> int:
        """Execute async mutation then verify. Canonical async handshake entry point.

        Checks circuit breaker before mutating. Records success/failure on
        the circuit. Returns number of verify attempts made.
        """
        if self._circuit and self._circuit.is_open():
            raise CircuitOpenError(
                f"{self._circuit.dependency} is unavailable — circuit open"
            )
        try:
            await mutate()
            attempts = await self._verify(read, expected, context, retries, backoff)
            if self._circuit:
                self._circuit.record_success()
            return attempts
        except HandshakeError:
            if self._circuit:
                self._circuit.record_failure()
            raise

    async def guarded_mutation(
        self,
        read: Callable[[], Coroutine[None, None, T]],
        precondition: Callable[[T], bool],
        mutate: Callable[[], Coroutine[None, None, None]],
        postcondition: Callable[[T], bool],
        context: str,
        retries: int = _DEFAULT_RETRIES,
        backoff: float = _DEFAULT_BACKOFF,
    ) -> GuardedResult:
        """Async §25 handshake with pre-condition check (ADR-056).

        Template Method: read → precondition → _mutate_and_verify.
        Returns Skipped when precondition fails (state already moved).
        Returns Mutated on successful mutation + postcondition verify.
        Raises HandshakeError / CircuitOpenError on failure.
        """
        current = await read()
        if not precondition(current):
            return Skipped(state=current, context=context)
        attempts = await self._mutate_and_verify(
            mutate, read, postcondition, context, retries, backoff,
        )
        return Mutated(attempts=attempts, context=context)
