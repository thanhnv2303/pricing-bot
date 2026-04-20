from __future__ import annotations

from abc import ABC, abstractmethod

from pricing_bot.domain.pairs import PricePair
from pricing_bot.domain.quotes import PriceQuote


class ProviderError(RuntimeError):
    pass


class PriceProvider(ABC):
    name: str

    @abstractmethod
    async def supports(self, pair: PricePair) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def fetch_quote(self, pair: PricePair) -> PriceQuote:
        raise NotImplementedError


class StaticPriceProvider(PriceProvider):
    def __init__(self, quotes: dict[str, PriceQuote], name: str = "static") -> None:
        self.name = name
        self._quotes = quotes

    async def supports(self, pair: PricePair) -> bool:
        return pair.normalized_symbol in self._quotes

    async def fetch_quote(self, pair: PricePair) -> PriceQuote:
        quote = self._quotes.get(pair.normalized_symbol)
        if quote is None:
            return PriceQuote.unavailable(pair.normalized_symbol, self.name, "Pair is not supported")
        return quote
