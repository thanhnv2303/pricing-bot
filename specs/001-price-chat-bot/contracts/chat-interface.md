# Contract: Chat Interface

The application core receives normalized messages from platform adapters and
returns delivery-ready responses. Telegram and Discord adapters must translate
platform-specific events into this contract before invoking application logic.

## Inbound Message

```json
{
  "platform": "telegram",
  "platform_message_id": "123456",
  "platform_user_id": "98765",
  "platform_channel_id": "54321",
  "channel_type": "private",
  "display_name": "User Name",
  "text": "what is eth usdt today?",
  "received_at": "2026-04-20T10:15:30Z"
}
```

## Inbound Validation

- `platform` must be `telegram` or `discord`.
- `text` must be non-empty after trimming.
- Platform identifiers must be treated as opaque strings.
- Duplicate platform deliveries should map to the same idempotency key:
  `platform:platform_message_id`.

## Bot Response

```json
{
  "response_type": "price",
  "text": "ETH/USDT is 3,250.10 USDT. Source: binance last trade.",
  "correlation_id": "telegram:123456",
  "reply_to_platform_message_id": "123456"
}
```

## Response Types

- `price`: successful quote for a recognized pair.
- `unavailable`: recognized pair, but no current price can be returned.
- `clarification`: pair was ambiguous or invalid.
- `general_chat`: conversational response that is not a price lookup.
- `error`: user-safe fallback response.

## Required Behavior

- Price responses must include the normalized pair and quote context.
- Unavailable responses must not invent a price.
- Clarification responses must ask for a clearer pair symbol.
- Error responses must not expose internal exceptions, tokens, URLs, or stack
  traces.
- Telegram and Discord adapters must preserve equivalent user-visible behavior
  for the same normalized message.

## Contract Tests

- Given `eth usdt`, application returns `response_type=price` or `unavailable`
  for `ETH/USDT`.
- Given `uro/vnd`, application normalizes to `EUR/VND`.
- Given `hello bot`, application returns `general_chat`.
- Given an unknown pair-like token, application returns `clarification`.
- Given duplicate inbound message IDs, application does not send contradictory
  duplicate price responses.
