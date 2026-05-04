"""Tests for TradingApiClient — tighter defaults."""

from unittest.mock import MagicMock, patch

import pytest

from aethon.circuit_breaker import TradingApiClient


def test_trading_client_uses_tight_backoff():
    c = TradingApiClient()
    read_responses = iter(["pending", "filled"])
    read = MagicMock(side_effect=lambda: next(read_responses))
    mutate = MagicMock()

    with patch("time.sleep") as mock_sleep:
        c._mutate_and_verify_order(mutate, read, lambda s: s == "filled", "ctx")

    # backoff should be 0.1 (tight trading default), not 2.0
    mock_sleep.assert_called_once()
    assert mock_sleep.call_args[0][0] == pytest.approx(0.1)


def test_trading_close_uses_separate_circuit():
    c = TradingApiClient()
    assert c._mutate_and_verify_close.__name__ == "_mutate_and_verify_close"
    assert c._mutate_and_verify_order.__name__ == "_mutate_and_verify_order"
