import time
from enum import Enum


class _State(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    """CLOSED → OPEN → HALF-OPEN state machine.

    CLOSED:    all calls allowed; failures counted in a sliding window.
    OPEN:      calls rejected immediately (CircuitOpenError); no attempt made.
    HALF-OPEN: one probe call allowed after cooldown expires.

    Args:
        failure_threshold: number of failures within window_seconds to open.
        window_seconds:    sliding window for failure counting.
        cooldown_seconds:  how long to stay OPEN before allowing a probe.
        dependency:        name for error messages (e.g. "gitlab", "broker").
    """

    def __init__(
        self,
        failure_threshold: int,
        window_seconds: float,
        cooldown_seconds: float,
        dependency: str = "dependency",
    ) -> None:
        self._threshold = failure_threshold
        self._window = window_seconds
        self._cooldown = cooldown_seconds
        self._dependency = dependency
        self._state = _State.CLOSED
        self._failure_times: list[float] = []
        self._opened_at: float | None = None

    def is_open(self) -> bool:
        """Return True if calls should be rejected (circuit is OPEN)."""
        if self._state == _State.OPEN:
            if time.monotonic() - (self._opened_at or 0) >= self._cooldown:
                self._state = _State.HALF_OPEN
                return False
            return True
        return False

    def record_success(self) -> None:
        """Call after a successful mutation+verify cycle."""
        self._state = _State.CLOSED
        self._failure_times.clear()
        self._opened_at = None

    def record_failure(self) -> None:
        """Call after HandshakeError. Opens circuit if threshold exceeded."""
        now = time.monotonic()
        self._failure_times = [t for t in self._failure_times if now - t < self._window]
        self._failure_times.append(now)
        if len(self._failure_times) >= self._threshold:
            self._state = _State.OPEN
            self._opened_at = now

    @property
    def state(self) -> str:
        return self._state.value

    @property
    def dependency(self) -> str:
        return self._dependency
