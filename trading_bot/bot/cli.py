"""
CLI entry point for the trading bot.

Usage:
    python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000

Credentials are read from environment variables (see README):
    BINANCE_TESTNET_API_KEY
    BINANCE_TESTNET_API_SECRET
"""

from __future__ import annotations

import argparse
import os
import sys

from .client import FuturesTestnetClient, DEFAULT_BASE_URL
from .logging_config import setup_logger
from .orders import build_request_summary, format_order_result, place_order
from .validators import ValidationError, validate_order_params

logger = setup_logger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M).",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument(
        "--type", dest="order_type", required=True,
        choices=["MARKET", "LIMIT", "market", "limit"], help="Order type",
    )
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, default=None, help="Limit price (required for LIMIT orders)")
    parser.add_argument(
        "--base-url", default=DEFAULT_BASE_URL,
        help=f"Override API base URL (default: {DEFAULT_BASE_URL})",
    )
    return parser


def load_credentials() -> tuple[str, str]:
    api_key = os.environ.get("BINANCE_TESTNET_API_KEY", "")
    api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET", "")
    if not api_key or not api_secret:
        print(
            "ERROR: Missing API credentials.\n"
            "Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET as environment "
            "variables (see README.md for setup steps).",
            file=sys.stderr,
        )
        sys.exit(1)
    return api_key, api_secret


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        validated = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(build_request_summary(**{
        "symbol": validated["symbol"],
        "side": validated["side"],
        "order_type": validated["order_type"],
        "quantity": validated["quantity"],
        "price": validated["price"],
    }))
    print()

    api_key, api_secret = load_credentials()
    client = FuturesTestnetClient(api_key=api_key, api_secret=api_secret, base_url=args.base_url)

    result = place_order(
        client=client,
        symbol=validated["symbol"],
        side=validated["side"],
        order_type=validated["order_type"],
        quantity=validated["quantity"],
        price=validated["price"],
    )

    print(format_order_result(result))
    return 0 if result.success else 1


if __name__ == "__main__":
    sys.exit(main())
