# Pricing Bot

Telegram and Discord price chat bot for default pairs such as `EUR/VND`,
`USD/VND`, `EUR/USDT`, `BNB/USDT`, `ETH/USDT`, and `XAUT/USDT`.

The bot uses a shared Python conversation pipeline:

- deterministic pair parsing before any LLM fallback
- swappable price providers behind a registry
- OpenAI-compatible chat client for general chat
- `.env` configuration for local development
- SQLite storage by default, with a SQLAlchemy-style `DATABASE_URL` for later
  database changes

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Copy `.env.example` to `.env` and fill in real tokens:

```bash
cp .env.example .env
```

Required values:

- `TELEGRAM_BOT_TOKEN`
- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `DATABASE_URL`

For a Telegram-only run, set:

```dotenv
ENABLE_TELEGRAM=true
ENABLE_DISCORD=false
```

Create the local SQLite directory before the first run:

```bash
mkdir -p data
```

## Local Development

Run one local development message without live chat platforms:

```bash
PYTHONPATH=src python3 -m pricing_bot.main --message "eth usdt"
```

## Run Continuously

For Telegram-only local operation, validate configuration first:

```bash
scripts/run_telegram_bot.py --check-config
```

Then start the polling bot:

```bash
scripts/run_telegram_bot.py
```

The runner enables Telegram, disables Discord by default, loads `.env`, creates
the shared conversation service, and keeps Telegram polling online until
`Ctrl+C`.

Equivalent generic startup:

```bash
PYTHONPATH=src python3 -m pricing_bot.main
```

Use the generic startup when running both Telegram and Discord from the same
process. For Discord, keep `ENABLE_DISCORD=true` and provide
`DISCORD_BOT_TOKEN`.

## Telegram Notes

For Telegram channels, add the bot to the channel as an admin so it can receive
channel posts and send replies. For Telegram groups, disable BotFather privacy
mode with `/setprivacy` if the bot must hear normal group messages that do not
mention it.

The bot handles normal Telegram messages and channel posts, including:

```bash
usd/vnd
uro/vnd
eth usdt
usdt/eur
```

`usdt/eur` is resolved by looking up the supported reverse pair `EUR/USDT` and
returning the inverse rate.

Available commands:

- `/help` - show available commands and examples.
- `/price <pair>` - check a pair such as `/price ETH/USDT`.
- `/watch add <pair>` - add a pair to the hourly watched list.
- `/watch remove <pair>` - remove a pair from the watched list.
- `/watch list` - show watched pairs.
- `/report here` - enable the daily report in the current chat at 07:00 Europe/Rome.
- `/report time HH:MM [Timezone]` - change the daily report time, for example
  `/report time 08:30 Europe/Rome`.
- `/report now` - send the latest daily watched-pair report immediately.
- `/commands` - alias for `/help`.

The Telegram runner stores watched-pair snapshots every hour. Each configured
chat receives its report at the configured local time; the default is 07:00 in
the Italy timezone (`Europe/Rome`).

Run checks:

```bash
ruff check .
python3 -m py_compile $(find src tests -name '*.py' | sort)
pytest -q
```

Run type checking when mypy is installed:

```bash
mypy src
```

## Storage

The default local database is:

```text
sqlite+aiosqlite:///./data/pricing_bot.db
```

To switch storage later, update `DATABASE_URL` and provide the matching database
driver. Keep storage access behind `src/pricing_bot/storage/`.

## Smoke Tests

Use the local development harness first:

```bash
PYTHONPATH=src python3 -m pricing_bot.main --message "usd/vnd"
PYTHONPATH=src python3 -m pricing_bot.main --message "uro/vnd"
PYTHONPATH=src python3 -m pricing_bot.main --message "usdt/eur"
PYTHONPATH=src python3 -m pricing_bot.main --message "hello bot"
```

Then repeat representative messages in Telegram and Discord when real tokens are
configured.
