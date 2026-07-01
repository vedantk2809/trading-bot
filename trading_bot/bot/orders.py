"""
Order placement logic sitting between the CLI and the raw API client.

This module is responsible for:
  - turning validated CLI input into a client.new_order() call
  - building a human-readable request summary
  - normalizing the response into a small OrderResult
  - translating client-layer exceptions into clean success/failure output
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from .client import BinanceAPIError, BinanceNetworkError, FuturesTestnetClient
from .logging_config import setup_logger

logger = setup_logger(__name__)


@dataclass
class OrderResult:
    success: bool
    symbol: str
    side: str
    order_type: str
    order_id: Optional[int] = None
    status: Optional[str] = None
    executed_qty: Optional[str] = None
    avg_price: Optional[str] = None
    raw_response: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None


def build_request_summary(symbol: str, side: str, order_type: str, quantity: float, price=None) -> str:
    lines = [
        "Order Request Summary",
        "----------------------",
        f"Symbol   : {symbol}",
        f"Side     : {side}",
        f"Type     : {order_type}",
        f"Quantity : {quantity}",
    ]
    if order_type == "LIMIT":
        lines.append(f"Price    : {price}")
    return "\n".join(lines)


def place_order(
    client: FuturesTestnetClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> OrderResult:
    """
    Place a MARKET or LIMIT order and return a normalized OrderResult.

    Never raises for expected API/network failures -- callers should
    check `result.success` and `result.error_message`. This keeps the
    CLI layer simple (print + set exit code) instead of needing
    try/except around every call site.
    """
    logger.info(
        "Placing order: symbol=%s side=%s type=%s qty=%s price=%s",
        symbol, side, order_type, quantity, price,
    )

    try:
        response = client.new_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
    except BinanceAPIError as exc:
        logger.error("Order failed (API error): %s", exc)
        return OrderResult(
            success=False,
            symbol=symbol,
            side=side,
            order_type=order_type,
            error_message=f"Binance API rejected the order: {exc.message} (code {exc.code})",
        )
    except BinanceNetworkError as exc:
        logger.error("Order failed (network error): %s", exc)
        return OrderResult(
            success=False,
            symbol=symbol,
            side=side,
            order_type=order_type,
            error_message=f"Network error while placing order: {exc}",
        )
    except Exception as exc:  # noqa: BLE001 - final safety net, always log unexpected errors
        logger.exception("Unexpected error placing order")
        return OrderResult(
            success=False,
            symbol=symbol,
            side=side,
            order_type=order_type,
            error_message=f"Unexpected error: {exc}",
        )

    result = OrderResult(
        success=True,
        symbol=response.get("symbol", symbol),
        side=response.get("side", side),
        order_type=response.get("type", order_type),
        order_id=response.get("orderId"),
        status=response.get("status"),
        executed_qty=response.get("executedQty"),
        avg_price=response.get("avgPrice"),
        raw_response=response,
    )
    logger.info(
        "Order placed successfully: orderId=%s status=%s executedQty=%s avgPrice=%s",
        result.order_id, result.status, result.executed_qty, result.avg_price,
    )
    return result


def format_order_result(result: OrderResult) -> str:
    if not result.success:
        return (
            "Order Response\n"
            "---------------\n"
            f"Result: FAILED\n"
            f"Reason: {result.error_message}"
        )

    avg_price = result.avg_price
    if avg_price in (None, "0", "0.00000"):
        avg_price = "N/A (market data not returned)"
    lines = [
        "Order Response",
        "---------------",
        f"Order ID      : {result.order_id}",
        f"Status        : {result.status}",
        f"Executed Qty  : {result.executed_qty}",
        f"Avg Price     : {avg_price}",
        "",
        "Result: SUCCESS",
    ]
    return "\n".join(lines)
