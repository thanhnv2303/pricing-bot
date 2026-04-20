# Contract: Price Provider

All price sources must implement the same provider behavior so the application
can add, remove, or replace providers without changing bot flow.

## Request

```json
{
  "base_symbol": "ETH",
  "quote_symbol": "USDT",
  "normalized_symbol": "ETH/USDT",
  "requested_at": "2026-04-20T10:15:30Z"
}
```

## Successful Quote

```json
{
  "status": "available",
  "normalized_symbol": "ETH/USDT",
  "price": "3250.10",
  "provider_name": "ccxt:binance",
  "quote_context": "last trade",
  "observed_at": "2026-04-20T10:15:29Z",
  "raw_metadata": {
    "exchange_symbol": "ETH/USDT"
  }
}
```

## Unavailable Quote

```json
{
  "status": "unavailable",
  "normalized_symbol": "XAUT/USDT",
  "provider_name": "ccxt",
  "reason": "No configured exchange currently supports XAUT/USDT",
  "observed_at": null,
  "raw_metadata": {}
}
```

## Provider Requirements

- Providers must return `available` only when a numeric positive price was
  obtained from an explicit data source.
- Providers must return `unavailable` instead of throwing for normal market
  misses, unsupported pairs, or provider outages that can be explained safely.
- Providers may throw only for programmer errors or unrecoverable configuration
  errors.
- Providers must not return stale cached quotes beyond configured cache policy.
- Providers must include `provider_name` and `quote_context` for user-facing
  transparency.

## Default Routing

| Pair Type | Initial Provider | Notes |
| --- | --- | --- |
| `EUR/VND`, `USD/VND` | Fiat provider | Endpoint and key are configurable. |
| `EUR/USDT` | CCXT provider, then fiat/crypto bridge if configured | Direct support depends on exchange markets. |
| `BNB/USDT`, `ETH/USDT` | CCXT provider | Uses configured exchange order. |
| `XAUT/USDT` | CCXT provider | Returns unavailable if no configured exchange supports it. |
| Other valid pairs | Provider registry | Tries enabled providers by capability. |

## Contract Tests

- Provider returns `available` with positive price for a mocked supported pair.
- Provider returns `unavailable` for unsupported `BASE/QUOTE`.
- Provider does not expose raw exceptions in user-safe reasons.
- Registry tries providers in configured order and stops on first available
  quote.
- Cache returns the same quote for duplicate requests within TTL and refreshes
  after TTL expires.
