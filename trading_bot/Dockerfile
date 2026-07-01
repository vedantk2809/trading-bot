# syntax=docker/dockerfile:1
FROM python:3.11-slim

WORKDIR /app

# Install dependencies first for better layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY bot/ ./bot/
COPY tests/ ./tests/

# Logs written by logging_config.py land here
RUN mkdir -p /app/logs

# Credentials are supplied at runtime, never baked into the image:
#   docker run --rm -it \
#     -e BINANCE_TESTNET_API_KEY=xxx \
#     -e BINANCE_TESTNET_API_SECRET=yyy \
#     -v $(pwd)/logs:/app/logs \
#     trading-bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
ENTRYPOINT ["python", "-m", "bot.cli"]
CMD ["--help"]
