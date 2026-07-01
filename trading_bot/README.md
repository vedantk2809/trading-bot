# Trading Bot — Binance Futures Testnet (USDT-M)

A small, structured Python CLI application that places **MARKET** and **LIMIT** orders
on **Binance Futures Testnet (USDT-M)**, built for a Python Developer application task.

- Clean separation between the API/client layer, order logic, validation, and CLI
- Structured logging of every request, response, and error to a rotating log file
- Full input validation with clear error messages
- 42 unit tests covering validators, the signed REST client, and order logic
- CI/CD via GitHub Actions (lint + test on 4 Python versions + Docker build check)
- Dockerized for one-command runs

## Project structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py           # Signed REST client for Binance Futures Testnet
│   ├── orders.py           # Order placement logic (summary, execution, result formatting)
│   ├── validators.py       # CLI input validation
│   ├── logging_config.py   # Console + rotating file logging setup
│   └── cli.py               # argparse-based CLI entry point
├── tests/
│   ├── test_client.py
│   ├── test_orders.py
│   └── test_validators.py
├── logs/                    # trading_bot.log written here at runtime
├── .github/
│   ├── workflows/ci.yml
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── CONTRIBUTING.md
├── LICENSE
└── .env.example
```

## Setup

### 1. Get Binance Futures Testnet credentials

1. Go to <https://testnet.binancefuture.com> and register / log in (you can use a GitHub
   account).
2. Once logged in, generate an **API Key** and **API Secret** from the testnet dashboard.
3. Testnet funds are provided automatically (fake USDT) so you can place real orders
   without risking real money.

### 2. Clone and install

```bash
git clone https://github.com/<your-username>/trading_bot.git
cd trading_bot
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure credentials

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```
BINANCE_TESTNET_API_KEY=your_testnet_api_key_here
BINANCE_TESTNET_API_SECRET=your_testnet_api_secret_here
```

Then export them into your shell (or use a tool like `direnv`/`python-dotenv` autoload):

```bash
export $(cat .env | xargs)          # macOS/Linux
```

On Windows PowerShell:

```powershell
Get-Content .env | ForEach-Object {
  if ($_ -match '^\s*([^#][^=]*)=(.*)$') {
    [System.Environment]::SetEnvironmentVariable($matches[1], $matches[2])
  }
}
```

## How to run

### Market order (BUY)

```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit order (SELL)

```bash
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

### Example output

```
Order Request Summary
----------------------
Symbol   : BTCUSDT
Side     : BUY
Type     : MARKET
Quantity : 0.01

Order Response
---------------
Order ID      : 3457123890
Status        : FILLED
Executed Qty  : 0.01
Avg Price     : 60123.40

Result: SUCCESS
```

On failure (bad input, API rejection, or network issue), the app prints a clear
`Result: FAILED` message with the reason, and exits with a non-zero status code —
the full detail is always in `logs/trading_bot.log`.

### CLI flags

| Flag | Required | Notes |
|---|---|---|
| `--symbol` | yes | e.g. `BTCUSDT` |
| `--side` | yes | `BUY` or `SELL` (case-insensitive) |
| `--type` | yes | `MARKET` or `LIMIT` (case-insensitive) |
| `--quantity` | yes | must be a positive number |
| `--price` | only for LIMIT | must not be set for MARKET orders |
| `--base-url` | no | defaults to `https://testnet.binancefuture.com` |

### Running with Docker

```bash
docker build -t trading-bot .
docker run --rm -it \
  -e BINANCE_TESTNET_API_KEY=your_key \
  -e BINANCE_TESTNET_API_SECRET=your_secret \
  -v $(pwd)/logs:/app/logs \
  trading-bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

Or with `docker-compose` (reads `.env` automatically):

```bash
docker compose run trading-bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

## Logging

Every request, response, and error is logged to **`logs/trading_bot.log`** (rotating,
5MB × 3 backups) as well as printed to the console. API signatures are redacted from
logs. Sample log lines:

```
2026-06-30 10:12:03 | INFO     | bot.client | REQUEST POST /fapi/v1/order | params={'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.01, 'timestamp': 1751270 ...}
2026-06-30 10:12:03 | INFO     | bot.client | RESPONSE POST /fapi/v1/order | status=200 | body={"orderId": 3457123890, "status": "FILLED", ...}
2026-06-30 10:12:03 | INFO     | bot.orders | Order placed successfully: orderId=3457123890 status=FILLED executedQty=0.01 avgPrice=60123.40
```

## Running tests

```bash
pytest tests/ -v --cov=bot --cov-report=term-missing
```

42 tests covering:
- Input validation (symbols, sides, order types, quantity/price rules)
- The signed REST client (signing, MARKET vs LIMIT param handling, API errors,
  network/timeout errors)
- Order placement logic and success/failure result formatting

## Assumptions

- Credentials are supplied via environment variables (`BINANCE_TESTNET_API_KEY` /
  `BINANCE_TESTNET_API_SECRET`), not CLI flags, to avoid leaking secrets into shell
  history or process listings.
- Implemented with direct REST calls (`requests` + HMAC-SHA256 signing) rather than
  `python-binance`, for full visibility into every request/response for logging.
- `timeInForce` defaults to `GTC` for LIMIT orders since the task didn't specify one.
- The suggested project structure in the assignment was followed as-is.
- This is a testnet-only tool; `--base-url` exists mainly for testability, not for
  pointing at production Binance.

## Bonus: additional order type

Not yet implemented in this submission — see `.github/ISSUE_TEMPLATE/feature_request.md`
for the intended shape of a Stop-Limit addition (`orders.py` would gain a
`place_stop_limit_order` function following the same validate → call client → normalize
result pattern already used for MARKET/LIMIT).

## License

MIT — see [LICENSE](LICENSE).
