class HandshakeError(RuntimeError):
    """Raised when a mutation cannot be verified within the retry budget."""


class CircuitOpenError(HandshakeError):
    """Raised when the circuit breaker is open — dependency unavailable.

    Subclass of HandshakeError so callers handle both the same way:
    alert, log, do not retry.
    """
