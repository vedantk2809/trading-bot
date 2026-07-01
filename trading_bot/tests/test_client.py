import json
from unittest.mock import MagicMock, patch

import pytest
import requests

from bot.client import (
    BinanceAPIError,
    BinanceNetworkError,
    FuturesTestnetClient,
)


@pytest.fixture
def client():
    return FuturesTestnetClient(api_key="test-key", api_secret="test-secret")


def _mock_response(status_code=200, payload=None, ok=None, text=None):
    resp = MagicMock()
    resp.status_code = status_code
    resp.ok = ok if ok is not None else 200 <= status_code < 300
    payload = payload or {}
    resp.text = text if text is not None else json.dumps(payload)
    resp.json.return_value = payload
    return resp


class TestSigning:
    def test_sign_adds_timestamp_and_signature(self, client):
        signed = client._sign({"symbol": "BTCUSDT"})
        assert "timestamp" in signed
        assert "recvWindow" in signed
        assert "signature" in signed
        assert signed["symbol"] == "BTCUSDT"

    def test_missing_credentials_raises(self):
        with pytest.raises(ValueError):
            FuturesTestnetClient(api_key="", api_secret="")


class TestNewOrder:
    def test_market_order_success(self, client):
        fake_response = _mock_response(
            200,
            {
                "orderId": 12345,
                "symbol": "BTCUSDT",
                "side": "BUY",
                "type": "MARKET",
                "status": "FILLED",
                "executedQty": "0.01",
                "avgPrice": "60000.00",
            },
        )
        with patch.object(client.session, "request", return_value=fake_response) as mock_req:
            result = client.new_order(symbol="BTCUSDT", side="BUY", order_type="MARKET", quantity=0.01)

        assert result["orderId"] == 12345
        assert result["status"] == "FILLED"
        # Ensure price/timeInForce are NOT sent for market orders
        _, kwargs = mock_req.call_args
        assert "price" not in kwargs["params"]
        assert "timeInForce" not in kwargs["params"]

    def test_limit_order_includes_price_and_tif(self, client):
        fake_response = _mock_response(
            200, {"orderId": 999, "status": "NEW", "symbol": "BTCUSDT"}
        )
        with patch.object(client.session, "request", return_value=fake_response) as mock_req:
            client.new_order(
                symbol="BTCUSDT", side="SELL", order_type="LIMIT", quantity=0.01, price=61000
            )
        _, kwargs = mock_req.call_args
        assert kwargs["params"]["price"] == 61000
        assert kwargs["params"]["timeInForce"] == "GTC"

    def test_limit_order_without_price_raises(self, client):
        with pytest.raises(ValueError):
            client.new_order(symbol="BTCUSDT", side="SELL", order_type="LIMIT", quantity=0.01)

    def test_api_error_raises_binance_api_error(self, client):
        fake_response = _mock_response(400, {"code": -1121, "msg": "Invalid symbol."}, ok=False)
        with patch.object(client.session, "request", return_value=fake_response):
            with pytest.raises(BinanceAPIError) as exc_info:
                client.new_order(symbol="BADSYM", side="BUY", order_type="MARKET", quantity=1)
        assert exc_info.value.code == -1121
        assert "Invalid symbol" in exc_info.value.message

    def test_timeout_raises_network_error(self, client):
        with patch.object(client.session, "request", side_effect=requests.exceptions.Timeout()):
            with pytest.raises(BinanceNetworkError):
                client.new_order(symbol="BTCUSDT", side="BUY", order_type="MARKET", quantity=1)

    def test_connection_error_raises_network_error(self, client):
        with patch.object(
            client.session, "request", side_effect=requests.exceptions.ConnectionError()
        ):
            with pytest.raises(BinanceNetworkError):
                client.new_order(symbol="BTCUSDT", side="BUY", order_type="MARKET", quantity=1)


class TestGetOrder:
    def test_get_order_signed(self, client):
        fake_response = _mock_response(200, {"orderId": 1, "status": "FILLED"})
        with patch.object(client.session, "request", return_value=fake_response) as mock_req:
            result = client.get_order("BTCUSDT", 1)
        assert result["status"] == "FILLED"
        _, kwargs = mock_req.call_args
        assert "signature" in kwargs["params"]
