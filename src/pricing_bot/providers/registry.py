from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from pricing_bot.domain.pairs import PricePair, make_pair
from pricing_bot.domain.quotes import PriceQuote, QuoteStatus
from pricing_bot.providers.base import PriceProvider


@dataclass(slots=True)
class CachedQuote:
    quote: PriceQuote
    expires_at: datetime


class ProviderRegistry:
    def __init__(self, providers: list[PriceProvider], cache_ttl_seconds: int = 30) -> None:
        self.providers = providers
        self.cache_ttl = timedelta(seconds=cache_ttl_seconds)
        self._cache: dict[str, CachedQuote] = {}

    async def fetch_quote(self, pair: PricePair) -> PriceQuote:
        cached = self._cache.get(pair.normalized_symbol)
        now = datetime.now(timezone.utc)
        if cached and cached.expires_at >= now:
            return cached.quote
        quote = await self._fetch_direct(pair, now)
        if quote.status == QuoteStatus.AVAILABLE:
            return quote
        reverse_pair = make_pair(pair.quote_symbol, pair.base_symbol)
        reverse_quote = await self._fetch_direct(reverse_pair, now)
        if reverse_quote.status == QuoteStatus.AVAILABLE:
            quote = _invert_quote(pair, reverse_quote)
            self._cache[pair.normalized_symbol] = CachedQuote(quote, now + self.cache_ttl)
            return quote
        return quote if quote.provider_name != "provider-registry" else reverse_quote

    async def _fetch_direct(self, pair: PricePair, now: datetime) -> PriceQuote:
        cached = self._cache.get(pair.normalized_symbol)
        if cached and cached.expires_at >= now:
            return cached.quote
        last_unavailable: PriceQuote | None = None
        for provider in self.providers:
            if not await provider.supports(pair):
                continue
            quote = await provider.fetch_quote(pair)
            if quote.status == QuoteStatus.AVAILABLE:
                self._cache[pair.normalized_symbol] = CachedQuote(quote, now + self.cache_ttl)
                return quote
            last_unavailable = quote
        if last_unavailable is not None:
            return last_unavailable
        return PriceQuote.unavailable(pair.normalized_symbol, "provider-registry", "No provider supports this pair")


def _invert_quote(pair: PricePair, quote: PriceQuote) -> PriceQuote:
    if quote.price is None:
        return PriceQuote.unavailable(pair.normalized_symbol, quote.provider_name, "Reverse pair price is unavailable")
    return PriceQuote.available(
        pair.normalized_symbol,
        Decimal("1") / quote.price,
        quote.provider_name,
        f"inverse of {quote.normalized_symbol} {quote.quote_context or ''}".strip(),
        quote.observed_at,
    )
