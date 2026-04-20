# Quickstart: Price Chat Bot

## Prerequisites

- Python 3.12
- Telegram bot token
- Discord bot token with message content intent enabled
- OpenAI-compatible chat API key and model name
- Fiat price provider key if the selected fiat provider requires one

## 1. Create Environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## 2. Configure `.env`

Create `.env` in the repository root:

```dotenv
TELEGRAM_BOT_TOKEN=replace-me
DISCORD_BOT_TOKEN=replace-me

OPENAI_API_KEY=replace-me
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4.1-mini

DATABASE_URL=sqlite+aiosqlite:///./data/pricing_bot.db

DEFAULT_CRYPTO_EXCHANGES=binance,bitfinex,kraken
FIAT_PROVIDER_BASE_URL=https://api.frankfurter.dev/v2/rates
FIAT_PROVIDER_API_KEY=
```

Use another OpenAI-compatible gateway by changing `OPENAI_BASE_URL` and
`OPENAI_MODEL`.

## 3. Initialize Storage

```bash
mkdir -p data
alembic upgrade head
```

SQLite is the default. To switch later, set `DATABASE_URL` to another SQLAlchemy
URL and run migrations against that database.

## 4. Run Checks

```bash
ruff check .
mypy src
pytest
```

## 5. Run Locally

```bash
python -m pricing_bot.main
```

## 6. Manual Smoke Tests

Run these in both Telegram and Discord:

1. Send `usd/vnd`; expect a `USD/VND` price or clear unavailable message.
2. Send `uro/vnd`; expect normalization to `EUR/VND`.
3. Send `eth usdt`; expect an `ETH/USDT` price or clear unavailable message.
4. Send `xaut/usdt`; expect a price if supported by configured exchanges or a
   clear unavailable message.
5. Send `what is bnb usdt today?`; expect a conversational price response.
6. Send `hello bot`; expect a general chat response, not a price response.
7. Repeat a price request quickly; expect no contradictory duplicate response.

## 7. Readiness Gates

The feature is ready for implementation tasks when:

- Configuration validation is defined and tested.
- Provider contract tests pass with mocked providers.
- Telegram and Discord adapters pass message normalization tests.
- Default pair parsing passes all examples from the spec.
- All changed source files remain below 300 code lines.
