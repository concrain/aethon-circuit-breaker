"""Tests for HandshakeRecord schema validation."""

import pytest
from pydantic import ValidationError

from aethon.circuit_breaker import HandshakeRecord


def test_record_valid():
    r = HandshakeRecord(
        timestamp="2026-05-04T10:00:00Z",
        service="worker-consumer",
        operation="apply_label",
        resource_id="42",
        expected_state="labels contains Testing",
        outcome="ok",
        attempts=1,
    )
    assert r.outcome == "ok"
    assert r.duration_ms is None


def test_record_retried_ok():
    r = HandshakeRecord(
        timestamp="2026-05-04T10:00:00Z",
        service="worker-consumer",
        operation="merge_mr",
        resource_id="!7",
        expected_state="mr.state == merged",
        outcome="retried_ok",
        attempts=3,
        duration_ms=4500,
    )
    assert r.attempts == 3


def test_record_invalid_outcome():
    with pytest.raises(ValidationError):
        HandshakeRecord(
            timestamp="2026-05-04T10:00:00Z",
            service="svc",
            operation="op",
            resource_id="1",
            expected_state="x",
            outcome="unknown_outcome",
            attempts=1,
        )


def test_record_circuit_open():
    r = HandshakeRecord(
        timestamp="2026-05-04T10:00:00Z",
        service="worker-consumer",
        operation="close_position",
        resource_id="BTC-USD",
        expected_state="position.size == 0",
        outcome="circuit_open",
        attempts=0,
        error="trading-broker is unavailable — circuit open",
    )
    assert r.attempts == 0
    assert r.error is not None
