from __future__ import annotations

from pricing_bot.domain.pairs import PricePair
from pricing_bot.domain.quotes import PriceQuote
from pricing_bot.providers.registry import ProviderRegistry
from pricing_bot.storage.repositories import SQLiteRepository


class PriceService:
    def __init__(self, registry: ProviderRegistry, repository: SQLiteRepository | None = None) -> None:
        self.registry = registry
        self.repository = repository

    async def lookup(self, pair: PricePair) -> PriceQuote:
        if self.repository is not None:
            await self.repository.save_pair(pair)
        quote = await self.registry.fetch_quote(pair)
        if self.repository is not None:
            await self.repository.save_quote(quote)
        return quote
