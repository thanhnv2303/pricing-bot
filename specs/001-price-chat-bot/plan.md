# Implementation Plan: Price Chat Bot

**Branch**: `001-price-chat-bot` | **Date**: 2026-04-20 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-price-chat-bot/spec.md`

## Summary

Build an async Python bot service that runs Telegram and Discord adapters over a
shared conversation pipeline. The pipeline normalizes chat messages, detects
price-pair intent, fetches market quotes through swappable provider interfaces,
and uses an OpenAI-compatible chat client for general chat and ambiguous
natural-language requests. Configuration is loaded from environment variables
with `.env` support. Storage starts on SQLite through SQLAlchemy so the database
can later move to PostgreSQL or another SQL backend by changing `DATABASE_URL`
and migrations.

## Technical Context

**Language/Version**: Python 3.12  
**Primary Dependencies**: `python-telegram-bot`, `discord.py`, `openai`,
`python-dotenv`, `SQLAlchemy`, `aiosqlite`, `httpx`, `pydantic`, `ccxt`,
`alembic`, `pytest`, `pytest-asyncio`, `respx`, `ruff`, `mypy`  
**Storage**: SQLite via SQLAlchemy async engine using `DATABASE_URL`; default
`sqlite+aiosqlite:///./data/pricing_bot.db`; migration path managed by Alembic  
**Testing**: pytest with async tests, mocked chat adapters, mocked HTTP price
providers, SQLite test database, and contract tests for message/quote behavior  
**Target Platform**: Long-running Linux service for Telegram and Discord bot
connections; local development with `.env`  
**Project Type**: Python chat-bot service with external chat platform adapters  
**Performance Goals**: 95% of valid default-pair requests complete within 5
seconds; avoid duplicate replies for repeated platform deliveries  
**Constraints**: No invented prices; all source code files below 300 code lines;
secrets only from environment variables; provider and storage implementations
must be replaceable behind interfaces  
**Scale/Scope**: One bot instance initially; supports both platforms, six default
pairs, valid custom pairs, general chat, and stored request/quote history

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Maintainability**: PASS. The design separates platform adapters, intent
  detection, price lookup, LLM chat, storage repositories, and configuration.
  Each module has a single responsibility and explicit interface.
- **Modular structure**: PASS. Domain logic lives under `pricing_bot/domain`,
  application services under `pricing_bot/application`, provider adapters under
  `pricing_bot/providers`, platform adapters under `pricing_bot/platforms`, and
  persistence under `pricing_bot/storage`.
- **File size limit**: PASS. Planned modules are narrowly scoped; task
  generation must include a 300-code-line check for each changed source file.
- **Human-readable logic**: PASS. Deterministic pair parsing runs before LLM
  fallback, and unavailable/ambiguous outcomes are explicit response paths.
- **Verified change safety**: PASS. Plan includes unit, integration, contract,
  and manual smoke checks for Telegram, Discord, providers, and chat behavior.

## Project Structure

### Documentation (this feature)

```text
specs/001-price-chat-bot/
|-- plan.md
|-- research.md
|-- data-model.md
|-- quickstart.md
|-- contracts/
|   |-- chat-interface.md
|   |-- configuration.md
|   `-- price-provider.md
`-- tasks.md
```

### Source Code (repository root)

```text
src/pricing_bot/
|-- __init__.py
|-- main.py
|-- config.py
|-- logging.py
|-- application/
|   |-- conversation_service.py
|   |-- intent_service.py
|   |-- price_service.py
|   `-- response_service.py
|-- domain/
|   |-- intents.py
|   |-- messages.py
|   |-- pairs.py
|   `-- quotes.py
|-- llm/
|   |-- chat_client.py
|   |-- prompts.py
|   `-- tools.py
|-- platforms/
|   |-- base.py
|   |-- discord_adapter.py
|   `-- telegram_adapter.py
|-- providers/
|   |-- base.py
|   |-- ccxt_crypto.py
|   |-- exchangerate_fiat.py
|   `-- registry.py
|-- storage/
|   |-- database.py
|   |-- models.py
|   |-- repositories.py
|   `-- migrations/
`-- utils/
    |-- retry.py
    `-- text.py

tests/
|-- contract/
|-- integration/
|-- unit/
`-- fixtures/
```

**Structure Decision**: Use a single Python package with explicit submodules.
The package layout keeps platform adapters and provider integrations outside the
domain/application core. This satisfies the constitution and makes future
storage/provider replacement localized.

## Complexity Tracking

No constitution violations are planned.

## Phase 0: Research Summary

Research decisions are captured in [research.md](./research.md). Key decisions:

- Use the OpenAI SDK `AsyncOpenAI` client with `OPENAI_API_KEY`,
  `OPENAI_BASE_URL`, and `OPENAI_MODEL` so OpenAI-compatible gateways can be
  used.
- Load `.env` during local startup with `python-dotenv`, while keeping real
  deployment configuration in environment variables.
- Use SQLAlchemy async repositories over `DATABASE_URL`, with SQLite as the
  default and Alembic for migration discipline.
- Use `python-telegram-bot` and `discord.py` as separate async platform
  adapters feeding a shared application service.
- Use provider interfaces with CCXT for exchange-traded crypto/metal pairs and
  a Frankfurter v2 fiat provider for VND pairs.

## Phase 1: Design Summary

Design artifacts:

- [data-model.md](./data-model.md): entities, relationships, validations, and
  state transitions.
- [contracts/chat-interface.md](./contracts/chat-interface.md): platform message
  input and bot response contract.
- [contracts/configuration.md](./contracts/configuration.md): required and
  optional environment variables.
- [contracts/price-provider.md](./contracts/price-provider.md): quote-provider
  behavior and normalized response contract.
- [quickstart.md](./quickstart.md): setup, `.env`, migrations, tests, and manual
  smoke checks.

## Post-Design Constitution Check

- **Maintainability**: PASS. Artifacts preserve single-responsibility modules
  and explicit interfaces.
- **Modular structure**: PASS. The data model and contracts keep provider,
  platform, storage, LLM, and domain concerns separate.
- **File size limit**: PASS. The planned layout intentionally splits modules by
  responsibility and requires task-level file-size checks.
- **Human-readable logic**: PASS. Intent and quote states are explicit in the
  data model and contracts.
- **Verified change safety**: PASS. Quickstart and contracts define unit,
  integration, contract, and manual validation paths.
