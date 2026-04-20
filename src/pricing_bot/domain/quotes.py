from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum


class QuoteStatus(str, Enum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    STALE = "stale"


@dataclass(frozen=True, slots=True)
class PriceQuote:
    normalized_symbol: str
    status: QuoteStatus
    provider_name: str
    price: Decimal | None = None
    quote_context: str | None = None
    observed_at: datetime | None = None
    reason: str | None = None
    raw_metadata: dict[str, object] = field(default_factory=dict)

    @classmethod
    def available(
        cls,
        normalized_symbol: str,
        price: Decimal | str | float,
        provider_name: str,
        quote_context: str,
        observed_at: datetime | None = None,
    ) -> PriceQuote:
        return cls(
            normalized_symbol=normalized_symbol,
            status=QuoteStatus.AVAILABLE,
            provider_name=provider_name,
            price=Decimal(str(price)),
            quote_context=quote_context,
            observed_at=observed_at,
        )

    @classmethod
    def unavailable(cls, normalized_symbol: str, provider_name: str, reason: str) -> PriceQuote:
        return cls(
            normalized_symbol=normalized_symbol,
            status=QuoteStatus.UNAVAILABLE,
            provider_name=provider_name,
            reason=reason,
        )
