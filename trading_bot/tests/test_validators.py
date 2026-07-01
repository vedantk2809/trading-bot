import pytest

from bot.validators import (
    ValidationError,
    validate_order_params,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


class TestValidateSymbol:
    def test_valid_symbol_uppercased(self):
        assert validate_symbol("btcusdt") == "BTCUSDT"

    def test_valid_symbol_already_upper(self):
        assert validate_symbol("ETHUSDT") == "ETHUSDT"

    def test_empty_symbol_raises(self):
        with pytest.raises(ValidationError):
            validate_symbol("")

    def test_symbol_with_invalid_chars_raises(self):
        with pytest.raises(ValidationError):
            validate_symbol("BTC-USDT")

    def test_symbol_too_short_raises(self):
        with pytest.raises(ValidationError):
            validate_symbol("BTC")


class TestValidateSide:
    @pytest.mark.parametrize("raw,expected", [("buy", "BUY"), ("SELL", "SELL"), ("Sell", "SELL")])
    def test_valid_sides(self, raw, expected):
        assert validate_side(raw) == expected

    def test_invalid_side_raises(self):
        with pytest.raises(ValidationError):
            validate_side("HOLD")

    def test_empty_side_raises(self):
        with pytest.raises(ValidationError):
            validate_side("")


class TestValidateOrderType:
    @pytest.mark.parametrize("raw,expected", [("market", "MARKET"), ("LIMIT", "LIMIT")])
    def test_valid_types(self, raw, expected):
        assert validate_order_type(raw) == expected

    def test_invalid_type_raises(self):
        with pytest.raises(ValidationError):
            validate_order_type("STOP")


class TestValidateQuantity:
    def test_valid_quantity(self):
        assert validate_quantity("0.5") == 0.5

    def test_zero_quantity_raises(self):
        with pytest.raises(ValidationError):
            validate_quantity(0)

    def test_negative_quantity_raises(self):
        with pytest.raises(ValidationError):
            validate_quantity(-1.5)

    def test_non_numeric_quantity_raises(self):
        with pytest.raises(ValidationError):
            validate_quantity("abc")


class TestValidatePrice:
    def test_limit_requires_price(self):
        with pytest.raises(ValidationError):
            validate_price(None, "LIMIT")

    def test_limit_valid_price(self):
        assert validate_price("100.5", "LIMIT") == 100.5

    def test_limit_negative_price_raises(self):
        with pytest.raises(ValidationError):
            validate_price(-5, "LIMIT")

    def test_market_with_price_raises(self):
        with pytest.raises(ValidationError):
            validate_price(100, "MARKET")

    def test_market_without_price_ok(self):
        assert validate_price(None, "MARKET") is None


class TestValidateOrderParams:
    def test_full_market_order(self):
        result = validate_order_params("btcusdt", "buy", "market", "0.01")
        assert result == {
            "symbol": "BTCUSDT",
            "side": "BUY",
            "order_type": "MARKET",
            "quantity": 0.01,
            "price": None,
        }

    def test_full_limit_order(self):
        result = validate_order_params("ethusdt", "sell", "limit", "1", price="3000")
        assert result["price"] == 3000.0
        assert result["order_type"] == "LIMIT"

    def test_limit_order_missing_price_raises(self):
        with pytest.raises(ValidationError):
            validate_order_params("btcusdt", "buy", "limit", "0.01")
