# Contract: Configuration

Configuration is read from process environment variables. Local development may
load these values from `.env`; deployment should inject them directly.

## Required Variables

| Variable | Purpose |
| --- | --- |
| `TELEGRAM_BOT_TOKEN` | Enables the Telegram adapter. |
| `DISCORD_BOT_TOKEN` | Enables the Discord adapter. |
| `OPENAI_API_KEY` | API key for the OpenAI-compatible chat provider. |
| `OPENAI_MODEL` | Chat model name used by the OpenAI-compatible chat client. |
| `DATABASE_URL` | SQLAlchemy database URL. Defaults to SQLite for local use. |

## Optional Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_BASE_URL` | Provider default | Base URL for OpenAI-compatible APIs. |
| `OPENAI_TEMPERATURE` | `0.2` | Controls conversational response variability. |
| `OPENAI_TIMEOUT_SECONDS` | `20` | Timeout for chat model calls. |
| `ENABLE_TELEGRAM` | `true` | Enables or disables Telegram adapter startup. |
| `ENABLE_DISCORD` | `true` | Enables or disables Discord adapter startup. |
| `PRICE_CACHE_TTL_SECONDS` | `30` | Reuses recent quotes for repeated requests. |
| `DEFAULT_CRYPTO_EXCHANGES` | `binance,bitfinex,kraken` | Ordered CCXT exchange fallback list. |
| `FIAT_PROVIDER_BASE_URL` | `https://api.frankfurter.dev/v2/rates` | Fiat exchange-rate endpoint base URL. |
| `FIAT_PROVIDER_API_KEY` | empty | Fiat provider API key when required by a non-default provider. |
| `LOG_LEVEL` | `INFO` | Application logging level. |

## Example `.env`

```dotenv
TELEGRAM_BOT_TOKEN=replace-me
DISCORD_BOT_TOKEN=replace-me

OPENAI_API_KEY=replace-me
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4.1-mini
OPENAI_TEMPERATURE=0.2
OPENAI_TIMEOUT_SECONDS=20

DATABASE_URL=sqlite+aiosqlite:///./data/pricing_bot.db

DEFAULT_CRYPTO_EXCHANGES=binance,bitfinex,kraken
FIAT_PROVIDER_BASE_URL=https://api.frankfurter.dev/v2/rates
FIAT_PROVIDER_API_KEY=

PRICE_CACHE_TTL_SECONDS=30
LOG_LEVEL=INFO
```

## Validation Rules

- Startup must fail fast if both chat adapters are disabled.
- Startup must fail fast if an enabled adapter is missing its bot token.
- Startup must fail fast if `OPENAI_API_KEY` or `OPENAI_MODEL` is missing while
  general chat is enabled.
- `DATABASE_URL` must be parseable by SQLAlchemy.
- `PRICE_CACHE_TTL_SECONDS` must be a non-negative integer.
- Secrets must never be logged.
