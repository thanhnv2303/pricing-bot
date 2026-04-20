# Research: Price Chat Bot

## Decision: Python 3.12 Async Service

Use Python 3.12 with one async runtime for Telegram, Discord, provider calls,
LLM calls, and storage operations.

**Rationale**: Both target chat platforms have mature async Python libraries,
and the bot is I/O-bound. A single async service keeps deployment simple while
allowing concurrent message handling.

**Alternatives considered**:

- Node.js: strong bot ecosystem, but user requested Python.
- Separate Telegram and Discord services: more deployment overhead and duplicated
  conversation logic for this initial scope.

## Decision: OpenAI-Compatible Chat Model

Use the OpenAI SDK `AsyncOpenAI` client configured from environment variables:
`OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`, `OPENAI_TEMPERATURE`, and
request timeout settings. General chat responses call
`client.chat.completions.create(...)`.

**Rationale**: The OpenAI SDK supports `base_url` and works with
OpenAI-compatible providers directly. Calling chat completions avoids an extra
LangChain wrapper for the normal-chat path while keeping the application code
provider-neutral.

**Alternatives considered**:

- LangChain wrapper: useful for tool orchestration, but unnecessary for the
  current normal-chat response path.
- Local-only model runtime: possible later through an OpenAI-compatible gateway,
  but not required for the first implementation plan.

## Decision: Deterministic Price Intent First, LLM Fallback Second

Parse obvious pair requests with deterministic normalization before invoking the
LLM. Use the LLM for conversational replies and ambiguous natural-language
messages, but never as the source of price values.

**Rationale**: This prevents invented prices, lowers LLM usage, and makes default
pair behavior testable. The LLM can still improve "what is eth usdt today?"
style messages and regular chat.

**Alternatives considered**:

- LLM-only intent routing: flexible but harder to test and more expensive.
- Command-only bot: simpler but does not satisfy natural-language and regular
  chat requirements.

## Decision: `.env` Support with Environment Override

Use `python-dotenv` during local startup to load `.env` values without overriding
already-set deployment environment variables.

**Rationale**: This matches local development needs while keeping production
configuration compatible with standard environment injection.

**Alternatives considered**:

- Hard-coded local config files: unsafe for secrets and less portable.
- Pydantic settings only: useful later, but user specifically requested `.env`
  file support.

## Decision: SQLAlchemy Async Storage with SQLite Default

Use SQLAlchemy async engine and repository interfaces. Default to
`sqlite+aiosqlite:///./data/pricing_bot.db`, with the URL fully configurable by
`DATABASE_URL`.

**Rationale**: SQLAlchemy documents SQLite URL formats and abstracts database
engines behind a common engine/session model. This keeps SQLite simple for local
use while leaving a clear path to PostgreSQL or another SQL backend.

**Alternatives considered**:

- Raw `sqlite3`: fewer dependencies, but harder to replace later.
- PostgreSQL first: more production-ready for scale, but heavier than needed for
  the first bot version.

## Decision: Provider Interfaces for Price Data

Use a `PriceProvider` interface with a provider registry. Initial adapters:

- `CcxtCryptoProvider` for exchange-traded pairs such as `BNB/USDT`, `ETH/USDT`,
  and `XAUT/USDT` when supported by configured exchanges.
- `ExchangeRateFiatProvider` for fiat pairs such as `EUR/VND` and `USD/VND`,
  defaulting to Frankfurter v2 rates.

**Rationale**: CCXT provides a unified exchange API with `fetch_ticker` and
market-loading behavior across many exchanges. Frankfurter v2 rates is a free
public API that supports `base` and `quotes` filters without an API key, while
the adapter still keeps fiat lookup behind a configurable provider boundary.

**Alternatives considered**:

- One hard-coded provider for every pair: faster to start but brittle and harder
  to change.
- Let the LLM answer prices: rejected because prices must come from explicit
  data providers.

## Decision: Separate Platform Adapters

Use `python-telegram-bot` for Telegram and `discord.py` for Discord, each
feeding a shared `ConversationService`.

**Rationale**: Both libraries support async bot handling and platform-specific
message APIs. Keeping adapters thin prevents Telegram or Discord concerns from
leaking into domain logic.

**Alternatives considered**:

- Use a bot framework abstraction over both platforms: may add unnecessary
  dependency and hide important platform behavior.
- Implement only one platform first: simpler, but the feature requires both.

## Decision: Testing and Quality Tooling

Use `pytest`, `pytest-asyncio`, `respx`, `ruff`, and `mypy`.

**Rationale**: pytest supports concise test discovery and assertions. Async
tests and HTTP mocks are needed for bot handlers and provider calls. Ruff and
mypy provide quick feedback for maintainability and type safety.

**Alternatives considered**:

- unittest only: built in, but less ergonomic for async fixtures and contract
  testing.
- No static typing: faster initially, but lower maintainability for provider and
  adapter boundaries.

## References

- OpenAI API quickstart: https://platform.openai.com/docs/quickstart/using-the-api
- python-dotenv docs: https://bbc2.github.io/python-dotenv/
- SQLAlchemy engine configuration: https://docs.sqlalchemy.org/en/20/core/engines.html
- python-telegram-bot docs: https://docs.python-telegram-bot.org/en/v21.3/telegram.ext.applicationbuilder.html
- discord.py quickstart: https://discordpy.readthedocs.io/en/v2.3.1/quickstart.html
- CCXT manual: https://github.com/ccxt/ccxt/wiki/manual
- Frankfurter v2 docs: https://frankfurter.dev/docs/
- pytest docs: https://docs.pytest.org/en/stable/getting-started.html
