---
description: "Task list for Price Chat Bot implementation"
---

# Tasks: Price Chat Bot

**Input**: Design documents from `/specs/001-price-chat-bot/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md
**Tests**: Included because the specification defines independent tests and the quickstart defines readiness gates.
**Organization**: Tasks are grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)
- All tasks include exact file paths

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish project packaging, directories, local configuration, and quality tooling.

- [X] T001 Create Python package and test directory structure from plan in src/pricing_bot/ and tests/
- [X] T002 Create pyproject.toml with Python 3.12 metadata, runtime dependencies, dev dependencies, ruff, mypy, and pytest config
- [X] T003 [P] Create .env.example from specs/001-price-chat-bot/contracts/configuration.md
- [X] T004 [P] Create .gitignore entries for .env, .venv/, data/, __pycache__/, .pytest_cache/, .mypy_cache/, and .ruff_cache
- [X] T005 [P] Create src/pricing_bot/__init__.py and src/pricing_bot/main.py application entrypoint placeholders
- [X] T006 [P] Create package __init__.py files in src/pricing_bot/application/, src/pricing_bot/domain/, src/pricing_bot/llm/, src/pricing_bot/platforms/, src/pricing_bot/providers/, src/pricing_bot/storage/, and src/pricing_bot/utils/
- [X] T007 [P] Create tests/conftest.py with asyncio pytest defaults and temporary database fixtures

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core contracts, configuration, persistence, and shared services required before any user story can run.

**CRITICAL**: No user story work can begin until this phase is complete.

- [X] T008 Create typed settings loader with python-dotenv support and validation in src/pricing_bot/config.py
- [X] T009 [P] Add configuration validation tests for required tokens, OpenAI settings, DATABASE_URL, and adapter toggles in tests/unit/test_config.py
- [X] T010 Create structured logging setup that redacts secrets in src/pricing_bot/logging.py
- [X] T011 [P] Define domain models for messages, intents, pairs, and quotes in src/pricing_bot/domain/messages.py, src/pricing_bot/domain/intents.py, src/pricing_bot/domain/pairs.py, and src/pricing_bot/domain/quotes.py
- [X] T012 [P] Define platform adapter protocol and normalized inbound/outbound message types in src/pricing_bot/platforms/base.py
- [X] T013 [P] Define price provider protocol, provider result types, and provider errors in src/pricing_bot/providers/base.py
- [X] T014 [P] Define OpenAI-compatible chat client interface and prompt constants in src/pricing_bot/llm/chat_client.py and src/pricing_bot/llm/prompts.py
- [X] T015 Create SQLAlchemy async engine/session factory using DATABASE_URL in src/pricing_bot/storage/database.py
- [X] T016 Create SQLAlchemy models for ChatUser, ChatChannel, ConversationMessage, PricePair, PriceQuote, PriceRequest, and BotResponse in src/pricing_bot/storage/models.py
- [X] T017 Create Alembic configuration and initial migration for storage tables in alembic.ini and src/pricing_bot/storage/migrations/
- [X] T018 Create repository methods for users, channels, messages, price pairs, quotes, requests, and responses in src/pricing_bot/storage/repositories.py
- [X] T019 [P] Add storage migration and repository tests using SQLite in tests/integration/test_storage.py
- [X] T020 Create retry and text normalization helpers in src/pricing_bot/utils/retry.py and src/pricing_bot/utils/text.py
- [X] T021 Create response formatting service for price, unavailable, clarification, general chat, and error responses in src/pricing_bot/application/response_service.py
- [X] T022 Verify foundational source files stay below 300 code lines using wc -l for src/pricing_bot/

**Checkpoint**: Foundation ready; user story implementation can now begin.

---

## Phase 3: User Story 1 - Check Default Price Pairs (Priority: P1) MVP

**Goal**: Users can ask for the six default pairs and receive a current price or clear unavailable-price message.

**Independent Test**: Ask for each default pair in a supported chat channel and verify that the bot returns a clear price or clear unavailable-price message.

### Tests for User Story 1

- [X] T023 [P] [US1] Add pair normalization tests for EUR/VND, USD/VND, EUR/USDT, BNB/USDT, ETH/USDT, XAUT/USDT, uro/vnd, eth usdt, and ethusdt in tests/unit/test_pairs.py
- [X] T024 [P] [US1] Add price provider contract tests for available, unavailable, provider order, and cache TTL behavior in tests/contract/test_price_provider_contract.py
- [X] T025 [P] [US1] Add default price lookup service tests covering price, unavailable, and duplicate request outcomes in tests/integration/test_default_price_lookup.py

### Implementation for User Story 1

- [X] T026 [P] [US1] Implement default pair constants and pair normalization in src/pricing_bot/domain/pairs.py
- [X] T027 [US1] Implement deterministic price intent detection for default pairs in src/pricing_bot/application/intent_service.py
- [X] T028 [P] [US1] Implement CCXT crypto provider for BNB/USDT, ETH/USDT, XAUT/USDT, and EUR/USDT in src/pricing_bot/providers/ccxt_crypto.py
- [X] T029 [P] [US1] Implement configurable fiat provider for EUR/VND and USD/VND in src/pricing_bot/providers/exchangerate_fiat.py
- [X] T030 [US1] Implement provider registry with cache TTL and ordered fallback in src/pricing_bot/providers/registry.py
- [X] T031 [US1] Implement price lookup orchestration, quote persistence, and unavailable handling in src/pricing_bot/application/price_service.py
- [X] T032 [US1] Implement core conversation flow for price requests, idempotency, persistence, and response selection in src/pricing_bot/application/conversation_service.py
- [X] T033 [US1] Add CLI/dev harness for exercising default price lookup without live chat platforms in src/pricing_bot/main.py
- [X] T034 [US1] Verify US1 with pytest tests/unit/test_pairs.py tests/contract/test_price_provider_contract.py tests/integration/test_default_price_lookup.py
- [X] T035 [US1] Verify changed US1 source files stay below 300 code lines using wc -l for src/pricing_bot/domain/, src/pricing_bot/application/, and src/pricing_bot/providers/

**Checkpoint**: User Story 1 works independently as the MVP.

---

## Phase 4: User Story 2 - Ask for Other Price Pairs (Priority: P2)

**Goal**: Users can request valid non-default pairs, and ambiguous or invalid pairs receive a clarification response.

**Independent Test**: Ask for a valid non-default pair, then ask for an invalid or ambiguous pair, and verify both outcomes clearly.

### Tests for User Story 2

- [X] T036 [P] [US2] Add non-default pair parsing and ambiguity tests in tests/unit/test_custom_pairs.py
- [X] T037 [P] [US2] Add custom pair provider-routing tests in tests/integration/test_custom_price_lookup.py
- [X] T038 [P] [US2] Add clarification response contract tests for invalid and ambiguous pairs in tests/contract/test_chat_interface_contract.py

### Implementation for User Story 2

- [X] T039 [US2] Extend pair normalization to support valid non-default BASE/QUOTE symbols in src/pricing_bot/domain/pairs.py
- [X] T040 [US2] Extend intent detection for non-default, invalid, and ambiguous pair-like messages in src/pricing_bot/application/intent_service.py
- [X] T041 [US2] Extend provider registry capability matching for custom pairs in src/pricing_bot/providers/registry.py
- [X] T042 [US2] Extend price service to persist unsupported and ambiguous PriceRequest states in src/pricing_bot/application/price_service.py
- [X] T043 [US2] Extend response formatting for clearer pair-symbol clarification prompts in src/pricing_bot/application/response_service.py
- [X] T044 [US2] Verify US2 with pytest tests/unit/test_custom_pairs.py tests/integration/test_custom_price_lookup.py tests/contract/test_chat_interface_contract.py
- [X] T045 [US2] Verify changed US2 source files stay below 300 code lines using wc -l for src/pricing_bot/domain/, src/pricing_bot/application/, and src/pricing_bot/providers/

**Checkpoint**: User Stories 1 and 2 both work independently.

---

## Phase 5: User Story 3 - Chat About Prices and General Topics (Priority: P3)

**Goal**: Users can ask conversational price questions and regular chat messages without losing price lookup priority.

**Independent Test**: Ask a natural-language price question, then send a general chat message, and verify the bot replies appropriately.

### Tests for User Story 3

- [X] T046 [P] [US3] Add OpenAI-compatible chat client tests with a fake client in tests/unit/test_chat_client.py
- [X] T047 [P] [US3] Add conversational price intent tests for messages such as what is ETH USDT today in tests/unit/test_conversational_intent.py
- [X] T048 [P] [US3] Add general chat flow tests proving non-price messages return general_chat responses in tests/integration/test_general_chat.py

### Implementation for User Story 3

- [X] T049 [US3] Implement OpenAI-compatible chat completion client using OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL, timeout, and temperature in src/pricing_bot/llm/openai_compatible.py
- [X] T050 [US3] Implement prompt text that forbids invented prices and routes price questions back to tools in src/pricing_bot/llm/prompts.py
- [X] T051 [US3] Implement LLM tool definitions or callable wrappers for price lookup in src/pricing_bot/llm/tools.py
- [X] T052 [US3] Extend intent service to use deterministic parsing first and LLM fallback second in src/pricing_bot/application/intent_service.py
- [X] T053 [US3] Extend conversation service to handle general_chat and conversational price responses in src/pricing_bot/application/conversation_service.py
- [X] T054 [US3] Verify US3 with pytest tests/unit/test_chat_client.py tests/unit/test_conversational_intent.py tests/integration/test_general_chat.py
- [X] T055 [US3] Verify changed US3 source files stay below 300 code lines using wc -l for src/pricing_bot/llm/ and src/pricing_bot/application/

**Checkpoint**: User Stories 1, 2, and 3 all work independently.

---

## Phase 6: User Story 4 - Use the Bot on Telegram and Discord (Priority: P4)

**Goal**: Telegram and Discord users get equivalent behavior for default-pair, custom-pair, and general-chat requests.

**Independent Test**: Run the same representative request set in Telegram and Discord and compare user-visible outcomes.

### Tests for User Story 4

- [X] T056 [P] [US4] Add Telegram adapter normalization and delivery tests in tests/unit/test_telegram_adapter.py
- [X] T057 [P] [US4] Add Discord adapter normalization and delivery tests in tests/unit/test_discord_adapter.py
- [X] T058 [P] [US4] Add cross-platform behavior contract tests using normalized messages in tests/contract/test_platform_parity.py

### Implementation for User Story 4

- [X] T059 [US4] Implement Telegram adapter with python-telegram-bot message handling and delivery in src/pricing_bot/platforms/telegram_adapter.py
- [X] T060 [US4] Implement Discord adapter with discord.py message handling, self-message ignore, and delivery in src/pricing_bot/platforms/discord_adapter.py
- [X] T061 [US4] Wire enabled adapters, shared services, storage, and graceful startup/shutdown in src/pricing_bot/main.py
- [X] T062 [US4] Add platform startup validation for enabled adapters and tokens in src/pricing_bot/config.py
- [X] T063 [US4] Verify US4 with pytest tests/unit/test_telegram_adapter.py tests/unit/test_discord_adapter.py tests/contract/test_platform_parity.py
- [X] T064 [US4] Verify changed US4 source files stay below 300 code lines using wc -l for src/pricing_bot/platforms/ and src/pricing_bot/main.py

**Checkpoint**: All user stories work and can be validated through platform adapters.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Complete documentation, full validation, and release readiness.

- [X] T065 [P] Create README.md with setup, .env, migrations, run commands, and bot smoke-test steps
- [X] T066 [P] Update specs/001-price-chat-bot/quickstart.md if implementation commands differ from the plan
- [X] T067 [P] Add security-focused tests ensuring errors never expose credentials or tracebacks in tests/unit/test_safe_errors.py
- [X] T068 Run ruff check . and fix reported issues in src/pricing_bot/ and tests/
- [X] T069 Run mypy src and fix reported typing issues in src/pricing_bot/
- [X] T070 Run pytest and fix failures across tests/
- [X] T071 Run manual smoke tests from specs/001-price-chat-bot/quickstart.md in development mode and record results in specs/001-price-chat-bot/smoke-test-results.md
- [X] T072 Check all source files remain below 300 code lines and split any violations in src/pricing_bot/

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies.
- **Foundational (Phase 2)**: Depends on Setup completion; blocks all user stories.
- **User Story 1 (Phase 3)**: Depends on Foundational; delivers MVP price lookup for default pairs.
- **User Story 2 (Phase 4)**: Depends on Foundational and benefits from US1 provider flow; can be validated independently through custom-pair tests.
- **User Story 3 (Phase 5)**: Depends on Foundational and US1 price flow because chat must prioritize price lookup.
- **User Story 4 (Phase 6)**: Depends on shared conversation behavior from US1-US3 to prove platform parity.
- **Polish (Phase 7)**: Depends on all desired user stories.

### User Story Dependencies

- **US1**: MVP and first independently deployable slice.
- **US2**: Extends pair parsing/provider routing after US1.
- **US3**: Extends conversation behavior after US1 price lookup exists.
- **US4**: Wires platform adapters after shared behavior is validated.

### Within Each User Story

- Tests before implementation.
- Domain parsing before services.
- Provider adapters before provider registry integration.
- Application services before platform adapters.
- Verification and 300-line checks before moving to the next story.

---

## Parallel Opportunities

- T003-T007 can run in parallel after T002 is defined.
- T009, T011, T012, T013, T014, T019 can run in parallel with other foundational work once paths exist.
- US1 tests T023-T025 can run in parallel; provider tasks T028 and T029 can run in parallel.
- US2 tests T036-T038 can run in parallel.
- US3 tests T046-T048 can run in parallel.
- US4 tests T056-T058 can run in parallel; Telegram and Discord adapters T059 and T060 can run in parallel.
- Polish documentation and safe-error tests T065-T067 can run in parallel.

---

## Parallel Example: User Story 1

```bash
Task: "T023 [P] [US1] Add pair normalization tests in tests/unit/test_pairs.py"
Task: "T024 [P] [US1] Add price provider contract tests in tests/contract/test_price_provider_contract.py"
Task: "T025 [P] [US1] Add default price lookup service tests in tests/integration/test_default_price_lookup.py"
Task: "T028 [P] [US1] Implement CCXT crypto provider in src/pricing_bot/providers/ccxt_crypto.py"
Task: "T029 [P] [US1] Implement configurable fiat provider in src/pricing_bot/providers/exchangerate_fiat.py"
```

## Parallel Example: User Story 2

```bash
Task: "T036 [P] [US2] Add non-default pair parsing tests in tests/unit/test_custom_pairs.py"
Task: "T037 [P] [US2] Add custom pair provider-routing tests in tests/integration/test_custom_price_lookup.py"
Task: "T038 [P] [US2] Add clarification contract tests in tests/contract/test_chat_interface_contract.py"
```

## Parallel Example: User Story 3

```bash
Task: "T046 [P] [US3] Add OpenAI-compatible chat client tests in tests/unit/test_chat_client.py"
Task: "T047 [P] [US3] Add conversational price intent tests in tests/unit/test_conversational_intent.py"
Task: "T048 [P] [US3] Add general chat flow tests in tests/integration/test_general_chat.py"
```

## Parallel Example: User Story 4

```bash
Task: "T056 [P] [US4] Add Telegram adapter tests in tests/unit/test_telegram_adapter.py"
Task: "T057 [P] [US4] Add Discord adapter tests in tests/unit/test_discord_adapter.py"
Task: "T058 [P] [US4] Add cross-platform behavior contract tests in tests/contract/test_platform_parity.py"
Task: "T059 [US4] Implement Telegram adapter in src/pricing_bot/platforms/telegram_adapter.py"
Task: "T060 [US4] Implement Discord adapter in src/pricing_bot/platforms/discord_adapter.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational infrastructure.
3. Complete Phase 3: User Story 1.
4. Stop and validate default price lookup with automated tests and the CLI/dev harness.

### Incremental Delivery

1. Deliver US1 default-pair lookup.
2. Add US2 custom-pair lookup and clarification behavior.
3. Add US3 conversational chat behavior and LLM fallback.
4. Add US4 Telegram and Discord adapters for platform parity.
5. Complete polish checks and manual smoke tests.

### Team Parallel Strategy

1. One developer owns foundational config/storage.
2. One developer owns provider contracts and price lookup.
3. One developer owns LLM and conversation behavior after US1 interfaces settle.
4. One developer owns Telegram/Discord adapters after platform contract tests exist.

---

## Notes

- Do not store real secrets in the repository.
- Do not let LLM responses invent prices; all price values must come from providers.
- Keep source files below 300 code lines; split modules by responsibility.
- Commit after each completed phase or logical group.
