# Contributing

Thanks for your interest in improving this project! This is a small, portfolio-scale
trading bot for Binance Futures Testnet, but it's built with the same standards you'd
expect from a production codebase — contributions are welcome.

## Getting started

1. Fork the repo and clone your fork.
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your own Binance Futures Testnet credentials
   (see README for how to get them).
4. Create a branch for your change:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development workflow

- Keep the layered structure intact: `client.py` (raw API), `orders.py` (business logic),
  `validators.py` (input checks), `cli.py` (entry point). Avoid mixing concerns across layers.
- Every new code path should have a corresponding test in `tests/`.
- Run the full test suite before opening a PR:
  ```bash
  pytest tests/ -v --cov=bot
  ```
- Run the linter:
  ```bash
  flake8 bot/ tests/ --max-line-length=110 --extend-ignore=E203,W503
  ```
- Log meaningfully: use `logger.info` for request/response lifecycle events and
  `logger.error`/`logger.exception` for failures. Avoid noisy debug-level spam in the
  default log path.

## Commit messages

Use short, descriptive commit messages in the imperative mood, e.g.
`Add validation for negative quantities`, not `Fixed stuff`.

## Submitting a pull request

1. Make sure `pytest` and `flake8` both pass locally (CI will also check this).
2. Update `README.md` if you've changed setup steps, CLI flags, or behavior.
3. Open a PR against `main` with a clear description of what changed and why.
4. Link any related issue.

## Reporting bugs / requesting features

Please use the issue templates under `.github/ISSUE_TEMPLATE/` — they help make sure
bug reports include enough detail (steps to reproduce, logs, environment) to act on quickly.

## Code of conduct

Be respectful and constructive. This is a learning-oriented project; questions and
first-time contributions are very welcome.
