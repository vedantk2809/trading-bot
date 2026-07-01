"""
trading_bot.bot

A small, structured client for placing orders on Binance Futures
Testnet (USDT-M). Split into:

- client.py           low-level signed REST client
- orders.py           order placement / business logic
- validators.py       CLI input validation
- logging_config.py   structured logging to console + file
- cli.py              command-line entry point
"""

__version__ = "1.0.0"
