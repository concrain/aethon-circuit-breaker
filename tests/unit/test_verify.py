"""Tests for ApiClient._verify and _mutate_and_verify."""

from unittest.mock import MagicMock, call, patch

import pytest

from aethon.circuit_breaker import ApiClient, HandshakeError


class _ConcreteClient(ApiClient):
    """Minimal concrete subclass for testing."""


def _client() -> _ConcreteClient:
    return _ConcreteClient()


def test_verify_succeeds_first_attempt():
    read = MagicMock(return_value="ok")
    c = _client()
    attempts = c._verify(read, lambda s: s == "ok", "ctx")
    assert attempts == 1
    read.assert_called_once()


def test_verify_succeeds_on_retry():
    responses = iter(["pending", "ok"])
    read = MagicMock(side_effect=lambda: next(responses))
    c = _client()
    with patch("time.sleep") as mock_sleep:
        attempts = c._verify(read, lambda s: s == "ok", "ctx", retries=3, backoff=1.0)
    assert attempts == 2
    mock_sleep.assert_called_once_with(1.0)


def test_verify_raises_after_exhaustion():
    read = MagicMock(return_value="pending")
    c = _client()
    with patch("time.sleep"), pytest.raises(HandshakeError, match="3 attempts"):
        c._verify(read, lambda s: s == "ok", "ctx", retries=3, backoff=0.0)
    assert read.call_count == 3


def test_verify_linear_backoff():
    read = MagicMock(return_value="pending")
    c = _client()
    with patch("time.sleep") as mock_sleep, pytest.raises(HandshakeError):
        c._verify(read, lambda s: False, "ctx", retries=4, backoff=2.0)
    assert mock_sleep.call_args_list == [call(2.0), call(4.0), call(6.0)]


def test_mutate_and_verify_calls_mutate_then_verify():
    mutate = MagicMock()
    read = MagicMock(return_value="confirmed")
    c = _client()
    c._mutate_and_verify(mutate, read, lambda s: s == "confirmed", "ctx")
    mutate.assert_called_once()
    read.assert_called_once()


def test_mutate_and_verify_raises_on_failure():
    mutate = MagicMock()
    read = MagicMock(return_value="pending")
    c = _client()
    with patch("time.sleep"), pytest.raises(HandshakeError):
        c._mutate_and_verify(mutate, read, lambda s: False, "ctx", retries=2, backoff=0.0)
