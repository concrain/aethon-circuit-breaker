from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class HandshakeRecord(BaseModel):
    """Audit record emitted by ApiClient._mutate_and_verify() on every mutation attempt.

    Validates against infra/schemas/api-handshake/v1/schema.json.
    """

    timestamp: str
    service: str
    operation: str
    resource_id: str
    expected_state: str
    outcome: Literal["ok", "retried_ok", "handshake_failed", "circuit_open"]
    attempts: int
    duration_ms: int | None = None
    error: str | None = None
    trace_id: str | None = None
