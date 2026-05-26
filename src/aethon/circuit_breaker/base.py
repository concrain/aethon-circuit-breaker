from __future__ import annotations

import time
from abc import ABC
from collections.abc import Callable
from typing import TypeVar

from .circuit_breaker import CircuitBreaker
from .exceptions import CircuitOpenError, HandshakeError
from .results import GuardedResult, Mutated, Skipped

T = TypeVar("T")

_DEFAULT_RETRIES = 3
_DEFAULT_BACKOFF = 2.0


class ApiClient(ABC):
    """Base class for all external API clients.

    Provides the universal handshake protocol (ADR-031):
      mutate → verify (read-back) → retry with backoff → HandshakeError

    Subclasses implement domain-specific methods that call _mutate_and_verify().
    No service writes raw requests.post() / httpx mutation calls inline.

    The circuit breaker is optional at construction. When provided it gates every
    _mutate_and_verify() call — a OPEN circuit raises CircuitOpenError immediately.
    """

    def __init__(self, circuit_breaker: CircuitBreaker | None = None) -> None:
        self._circuit = circuit_breaker

    def _verify(
        self,
        read: Callable[[], T],
        expected: Callable[[T], bool],
        context: str,
        retries: int = _DEFAULT_RETRIES,
        backoff: float = _DEFAULT_BACKOFF,
    ) -> int:
        """Read-back loop with linear backoff.

        Returns the number of attempts made on success.
        Raises HandshakeError when retries are exhausted.
        """
        for attempt in range(retries):
            state = read()
            if expected(state):
                return attempt + 1
            if attempt < retries - 1:
                time.sleep(backoff * (attempt + 1))
        raise HandshakeError(
            f"Handshake failed after {retries} attempts: {context}"
        )

    def _mutate_and_verify(
        self,
        mutate: Callable[[], None],
        read: Callable[[], T],
        expected: Callable[[T], bool],
        context: str,
        retries: int = _DEFAULT_RETRIES,
        backoff: float = _DEFAULT_BACKOFF,
    ) -> int:
        """Execute mutation then verify. Canonical handshake entry point.

        Checks circuit breaker before mutating. Records success/failure on
        the circuit. Returns number of verify attempts made.
        """
        if self._circuit and self._circuit.is_open():
            raise CircuitOpenError(
                f"{self._circuit.dependency} is unavailable — circuit open"
            )
        try:
            mutate()
            attempts = self._verify(read, expected, context, retries, backoff)
            if self._circuit:
                self._circuit.record_success()
            return attempts
        except HandshakeError:
            if self._circuit:
                self._circuit.record_failure()
            raise

    def guarded_mutation(
        self,
        read: Callable[[], T],
        precondition: Callable[[T], bool],
        mutate: Callable[[], None],
        postcondition: Callable[[T], bool],
        context: str,
        retries: int = _DEFAULT_RETRIES,
        backoff: float = _DEFAULT_BACKOFF,
    ) -> GuardedResult:
        """§25 handshake with pre-condition check (ADR-056).

        Template Method: read → precondition → _mutate_and_verify.
        Returns Skipped when precondition fails (state already moved).
        Returns Mutated on successful mutation + postcondition verify.
        Raises HandshakeError / CircuitOpenError on failure.
        """
        current = read()
        if not precondition(current):
            return Skipped(state=current, context=context)
        attempts = self._mutate_and_verify(
            mutate, read, postcondition, context, retries, backoff,
        )
        return Mutated(attempts=attempts, context=context)
