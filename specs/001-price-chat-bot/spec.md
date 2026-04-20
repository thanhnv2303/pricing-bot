# Feature Specification: Price Chat Bot

**Feature Branch**: `001-price-chat-bot`  
**Created**: 2026-04-20  
**Status**: Draft  
**Input**: User description: "build a telegram/discord bot to check price of uro/vnd ; usd/vnd euro/usdt ,bnb/usdt, eth/usdt; xaut/usdt; beside can chat with bot about also price and check other price pair and regular chat"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Check Default Price Pairs (Priority: P1)

As a chat user, I want to ask the bot for the latest price of common currency,
crypto, and metal-backed pairs so that I can quickly check market values without
leaving the conversation.

**Why this priority**: Price lookup is the primary value of the bot and must
work before broader conversation behavior matters.

**Independent Test**: Ask for each default pair in a supported chat channel and
verify that the bot returns a clear price or a clear unavailable-price message.

**Acceptance Scenarios**:

1. **Given** a user is in a supported chat channel, **When** they ask for
   `USD/VND`, **Then** the bot returns the latest available USD/VND price with
   the pair name and quote context.
2. **Given** a user asks for `EUR/VND`, `EUR/USDT`, `BNB/USDT`, `ETH/USDT`, or
   `XAUT/USDT`, **When** the price is available, **Then** the bot returns the
   requested pair and a readable current price.
3. **Given** the requested default pair cannot be priced at that moment,
   **When** the user asks for it, **Then** the bot explains that the price is
   unavailable and invites the user to try again.

---

### User Story 2 - Ask for Other Price Pairs (Priority: P2)

As a chat user, I want to ask for price pairs beyond the default list so that I
can use the same bot for broader market checks.

**Why this priority**: Additional pair lookup makes the bot useful beyond the
initial watchlist while keeping the core price workflow the same.

**Independent Test**: Ask for a valid non-default pair, then ask for an invalid
or ambiguous pair, and verify that the bot handles both outcomes clearly.

**Acceptance Scenarios**:

1. **Given** a user asks for a supported non-default pair, **When** the pair can
   be priced, **Then** the bot returns the pair and latest available price.
2. **Given** a user asks for an unknown, misspelled, or ambiguous pair, **When**
   the bot cannot identify exactly one pair, **Then** the bot asks for a clearer
   pair symbol instead of guessing silently.

---

### User Story 3 - Chat About Prices and General Topics (Priority: P3)

As a chat user, I want to converse with the bot about prices and ordinary chat
topics so that the bot feels useful during normal chat rather than only
responding to strict commands.

**Why this priority**: Conversational behavior improves usability after price
lookup is reliable.

**Independent Test**: Ask a natural-language price question, then send a general
chat message, and verify that the bot replies appropriately without losing the
ability to answer price requests.

**Acceptance Scenarios**:

1. **Given** a user asks "what is ETH USDT today?", **When** the bot understands
   the pair, **Then** it returns the ETH/USDT price in a conversational reply.
2. **Given** a user sends a regular chat message that is not a price request,
   **When** the message is allowed by bot policy, **Then** the bot responds in a
   helpful conversational way.
3. **Given** a user moves from general chat back to a price request, **When**
   they ask for a pair, **Then** the bot prioritizes the price lookup and returns
   a price response.

---

### User Story 4 - Use the Bot on Telegram and Discord (Priority: P4)

As a user of either supported chat platform, I want the same price lookup
behavior so that I can rely on the bot regardless of where I chat.

**Why this priority**: The feature explicitly targets both chat platforms, but
platform parity depends on the core price and conversation flows.

**Independent Test**: Run the same default-pair, non-default-pair, and general
chat checks in both supported chat platforms and compare the user-visible
behavior.

**Acceptance Scenarios**:

1. **Given** a user asks for a default pair on Telegram, **When** the price is
   available, **Then** the bot returns the same kind of readable price response
   expected in Discord.
2. **Given** a user asks for a default pair on Discord, **When** the price is
   available, **Then** the bot returns the same kind of readable price response
   expected in Telegram.

### Edge Cases

- The user writes `uro/vnd`; the bot treats this as an intended request for
  `EUR/VND` when context clearly indicates euro.
- The user omits a separator, such as `eth usdt` or `ethusdt`.
- The user uses lowercase, mixed case, extra spaces, punctuation, or natural
  language around a pair.
- The requested price pair exists but no current price is available.
- The requested pair is not recognized or could match multiple pairs.
- The chat service sends duplicate messages or the user repeats a request
  quickly.
- A general chat message contains a market symbol but is not asking for a price.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The bot MUST be available to users in Telegram and Discord chat
  channels.
- **FR-002**: The bot MUST support default price lookups for `EUR/VND`,
  `USD/VND`, `EUR/USDT`, `BNB/USDT`, `ETH/USDT`, and `XAUT/USDT`.
- **FR-003**: The bot MUST treat clear references to `uro/vnd` as `EUR/VND`.
- **FR-004**: Users MUST be able to request default pair prices through natural
  language, lowercase symbols, uppercase symbols, and common separators.
- **FR-005**: Users MUST be able to request prices for valid non-default pairs.
- **FR-006**: The bot MUST return a readable response containing the requested
  pair, the latest available price, and enough quote context for the user to
  understand what was priced.
- **FR-007**: If a price is unavailable, the bot MUST say that the price is
  unavailable instead of returning stale or invented values.
- **FR-008**: If a pair request is ambiguous or invalid, the bot MUST ask the
  user to provide a clearer pair symbol.
- **FR-009**: The bot MUST distinguish price requests from ordinary chat
  messages with enough accuracy that normal conversation does not always trigger
  a price lookup.
- **FR-010**: The bot MUST support conversational replies about prices and
  ordinary chat messages while preserving price lookup as the priority when a
  message contains a clear pair request.
- **FR-011**: The bot MUST provide consistent user-visible behavior across
  Telegram and Discord for the same request.
- **FR-012**: The bot MUST handle repeated or duplicate requests without sending
  contradictory price responses for the same request.
- **FR-013**: The bot MUST avoid exposing internal errors, credentials, or
  operational details in chat responses.

### Key Entities *(include if feature involves data)*

- **Chat User**: A person interacting with the bot in a supported chat channel.
  Key attributes include platform identity, display name, and conversation
  context needed to answer messages.
- **Chat Channel**: The place where a request arrives. Key attributes include
  platform, channel identifier, and whether the channel supports replies.
- **Price Pair**: A requested market pair such as `USD/VND` or `ETH/USDT`. Key
  attributes include base symbol, quote symbol, normalized pair name, and
  whether it is part of the default list.
- **Price Quote**: The latest available price response for a pair. Key
  attributes include pair, price value, quote context, availability status, and
  observation time.
- **Conversation Message**: A user message sent to the bot. Key attributes
  include text, sender, channel, detected intent, and referenced pair if one is
  present.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: At least 95% of valid default-pair requests return a price or a
  clear unavailable-price message within 5 seconds.
- **SC-002**: Users can request any default pair using natural language or pair
  symbols and receive the correct pair interpretation in at least 95% of test
  cases.
- **SC-003**: At least 90% of valid non-default pair requests return either a
  price or a clear unsupported-pair message without manual operator help.
- **SC-004**: The same representative request set produces equivalent
  user-visible outcomes in Telegram and Discord.
- **SC-005**: In user testing, at least 80% of participants can get a default
  pair price without reading setup instructions.
- **SC-006**: General chat messages that do not ask for prices avoid unwanted
  price lookup responses in at least 90% of representative test messages.

## Assumptions

- `uro/vnd` in the request means `EUR/VND`.
- The default tracked pairs are `EUR/VND`, `USD/VND`, `EUR/USDT`, `BNB/USDT`,
  `ETH/USDT`, and `XAUT/USDT`.
- The bot is intended for informational price lookup and casual conversation,
  not trading execution or financial advice.
- When a price cannot be determined confidently, the bot will ask for
  clarification or report unavailability rather than guessing.
- Users interact through ordinary chat messages; strict slash commands can be
  added later but are not required for the core experience.
