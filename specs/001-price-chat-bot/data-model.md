# Data Model: Price Chat Bot

## Entity: ChatUser

Represents a person interacting with the bot.

**Fields**:

- `id`: internal identifier
- `platform`: `telegram` or `discord`
- `platform_user_id`: user identifier from the platform
- `display_name`: latest observed user display name
- `created_at`: first seen timestamp
- `last_seen_at`: latest message timestamp

**Validation**:

- `(platform, platform_user_id)` must be unique.
- `platform` must be one of the supported platform values.

## Entity: ChatChannel

Represents a chat location where messages arrive.

**Fields**:

- `id`: internal identifier
- `platform`: `telegram` or `discord`
- `platform_channel_id`: channel, chat, or guild-channel identifier
- `channel_type`: private, group, supergroup, guild channel, or direct message
- `created_at`: first seen timestamp
- `last_seen_at`: latest activity timestamp

**Validation**:

- `(platform, platform_channel_id)` must be unique.
- Channel type must be recorded when provided by the platform.

## Entity: ConversationMessage

Stores normalized inbound and outbound chat messages.

**Fields**:

- `id`: internal identifier
- `platform`: source platform
- `platform_message_id`: message identifier from the platform
- `chat_user_id`: optional link to `ChatUser`
- `chat_channel_id`: link to `ChatChannel`
- `direction`: `inbound` or `outbound`
- `text`: normalized message text
- `detected_intent`: `price_lookup`, `general_chat`, `ambiguous`, or `unsupported`
- `referenced_pair_id`: optional link to `PricePair`
- `created_at`: message timestamp
- `correlation_id`: request/response correlation identifier

**Validation**:

- `(platform, platform_message_id, direction)` should be unique when platform
  IDs are available.
- Outbound messages must have a `correlation_id` linking them to an inbound
  message or internal request.

## Entity: PricePair

Represents a normalized market pair.

**Fields**:

- `id`: internal identifier
- `base_symbol`: normalized uppercase base symbol
- `quote_symbol`: normalized uppercase quote symbol
- `normalized_symbol`: `BASE/QUOTE`
- `is_default`: whether the pair belongs to the default watchlist
- `enabled`: whether users may request this pair
- `created_at`: creation timestamp

**Validation**:

- `normalized_symbol` must be unique.
- `base_symbol` and `quote_symbol` must be non-empty uppercase codes.
- Default pairs are `EUR/VND`, `USD/VND`, `EUR/USDT`, `BNB/USDT`, `ETH/USDT`,
  and `XAUT/USDT`.
- `uro/vnd` normalizes to `EUR/VND` only when context clearly means euro.

## Entity: PriceQuote

Represents a quote returned by a provider.

**Fields**:

- `id`: internal identifier
- `price_pair_id`: link to `PricePair`
- `provider_name`: provider that produced the quote
- `price`: decimal quote value
- `quote_context`: provider-specific display context, such as midpoint, last
  trade, or reference rate
- `observed_at`: provider observation timestamp
- `received_at`: bot receipt timestamp
- `status`: `available`, `unavailable`, or `stale`
- `raw_metadata`: optional JSON object with provider metadata

**Validation**:

- Available quotes must have a positive `price`.
- Unavailable quotes must include a user-safe reason.
- `observed_at` must not be in the future.

## Entity: PriceRequest

Represents a user's request for a pair price.

**Fields**:

- `id`: internal identifier
- `conversation_message_id`: inbound message that caused the request
- `price_pair_id`: requested normalized pair, if identified
- `raw_pair_text`: text fragment detected from the user message
- `status`: `received`, `resolved`, `ambiguous`, `unsupported`, or `failed`
- `price_quote_id`: optional link to the resulting quote
- `created_at`: request timestamp
- `completed_at`: completion timestamp

**Validation**:

- Resolved requests must reference a `PriceQuote`.
- Ambiguous or unsupported requests must store the original text that failed
  normalization.

## Entity: BotResponse

Represents a response selected for delivery.

**Fields**:

- `id`: internal identifier
- `conversation_message_id`: inbound message being answered
- `response_type`: `price`, `unavailable`, `clarification`, `general_chat`, or
  `error`
- `text`: final user-visible response
- `delivered`: delivery status
- `created_at`: response creation timestamp
- `delivered_at`: optional delivery timestamp

**Validation**:

- Error responses must be user-safe and must not expose credentials or internal
  tracebacks.
- Price responses must reference a resolved `PriceRequest`.

## Relationships

- `ChatUser` has many `ConversationMessage` records.
- `ChatChannel` has many `ConversationMessage` records.
- `ConversationMessage` may create one `PriceRequest`.
- `PricePair` has many `PriceRequest` and `PriceQuote` records.
- `PriceRequest` may resolve to one `PriceQuote`.
- `ConversationMessage` has zero or more `BotResponse` records.

## State Transitions

### PriceRequest

```text
received -> resolved
received -> ambiguous
received -> unsupported
received -> failed
failed -> resolved (only after retry)
```

### BotResponse

```text
created -> delivered
created -> failed
failed -> delivered (only after retry)
```
