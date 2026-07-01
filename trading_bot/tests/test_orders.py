from unittest.mock import MagicMock

import pytest

from bot.client import BinanceAPIError, BinanceNetworkError
from bot.orders import build_request_summary, format_order_result, place_order


@pytest.fixture
def mock_client():
    return MagicMock()


class TestBuildRequestSummary:
    def test_market_summary_excludes_price(self):
        summary = build_request_summary("BTCUSDT", "BUY", "MARKET", 0.01)
        assert "Price" not in summary
        assert "BTCUSDT" in summary

    def test_limit_summary_includes_price(self):
        summary = build_request_summary("BTCUSDT", "SELL", "LIMIT", 0.01, price=60000)
        assert "Price    : 60000" in summary


class TestPlaceOrder:
    def test_successful_order(self, mock_client):
        mock_client.new_order.return_value = {
            "symbol": "BTCUSDT", "side": "BUY", "type": "MARKET",
            "orderId": 1, "status": "FILLED", "executedQty": "0.01", "avgPrice": "60000",
        }
        result = place_order(mock_client, "BTCUSDT", "BUY", "MARKET", 0.01)
        assert result.success is True
        assert result.order_id == 1
        assert result.status == "FILLED"

    def test_api_error_returns_failed_result(self, mock_client):
        mock_client.new_order.side_effect = BinanceAPIError(400, -1121, "Invalid symbol.")
        result = place_order(mock_client, "BADSYM", "BUY", "MARKET", 0.01)
        assert result.success is False
        assert "Invalid symbol" in result.error_message

    def test_network_error_returns_failed_result(self, mock_client):
        mock_client.new_order.side_effect = BinanceNetworkError("timed out")
        result = place_order(mock_client, "BTCUSDT", "BUY", "MARKET", 0.01)
        assert result.success is False
        assert "Network error" in result.error_message

    def test_unexpected_error_returns_failed_result(self, mock_client):
        mock_client.new_order.side_effect = RuntimeError("boom")
        result = place_order(mock_client, "BTCUSDT", "BUY", "MARKET", 0.01)
        assert result.success is False
        assert "Unexpected error" in result.error_message


class TestFormatOrderResult:
    def test_format_success(self, mock_client):
        mock_client.new_order.return_value = {
            "symbol": "BTCUSDT", "side": "BUY", "type": "MARKET",
            "orderId": 42, "status": "FILLED", "executedQty": "0.01", "avgPrice": "60000",
        }
        result = place_order(mock_client, "BTCUSDT", "BUY", "MARKET", 0.01)
        text = format_order_result(result)
        assert "SUCCESS" in text
        assert "42" in text

    def test_format_failure(self, mock_client):
        mock_client.new_order.side_effect = BinanceAPIError(400, -2010, "Insufficient balance.")
        result = place_order(mock_client, "BTCUSDT", "BUY", "MARKET", 0.01)
        text = format_order_result(result)
        assert "FAILED" in text
        assert "Insufficient balance" in text
