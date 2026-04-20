from __future__ import annotations

import asyncio

from pricing_bot.domain.pairs import make_pair
from pricing_bot.domain.quotes import PriceQuote, QuoteStatus
from pricing_bot.providers.base import StaticPriceProvider
from pricing_bot.providers.registry import ProviderRegistry


def test_provider_returns_available_quote() -> None:
    async def run() -> None:
        pair = make_pair("ETH", "USDT")
        provider = StaticPriceProvider({"ETH/USDT": PriceQuote.available("ETH/USDT", "1", "fake", "last")})
        quote = await provider.fetch_quote(pair)
        assert quote.status == QuoteStatus.AVAILABLE
        assert quote.price is not None

    asyncio.run(run())


def test_provider_registry_unavailable_for_unsupported_pair() -> None:
    async def run() -> None:
        registry = ProviderRegistry([StaticPriceProvider({})])
        quote = await registry.fetch_quote(make_pair("NOPE", "USDT"))
        assert quote.status == QuoteStatus.UNAVAILABLE

    asyncio.run(run())


def test_registry_stops_on_first_available_quote() -> None:
    async def run() -> None:
        first = StaticPriceProvider({"ETH/USDT": PriceQuote.unavailable("ETH/USDT", "first", "down")}, "first")
        second = StaticPriceProvider({"ETH/USDT": PriceQuote.available("ETH/USDT", "2", "second", "last")}, "second")
        quote = await ProviderRegistry([first, second]).fetch_quote(make_pair("ETH", "USDT"))
        assert quote.provider_name == "second"

    asyncio.run(run())


def test_registry_cache_returns_same_quote() -> None:
    async def run() -> None:
        pair = make_pair("ETH", "USDT")
        quote = PriceQuote.available("ETH/USDT", "3", "fake", "last")
        registry = ProviderRegistry([StaticPriceProvider({"ETH/USDT": quote})], cache_ttl_seconds=30)
        assert await registry.fetch_quote(pair) is await registry.fetch_quote(pair)

    asyncio.run(run())


def test_registry_can_reverse_supported_pair() -> None:
    async def run() -> None:
        registry = ProviderRegistry(
            [StaticPriceProvider({"EUR/USDT": PriceQuote.available("EUR/USDT", "1.25", "fake", "last")})]
        )
        quote = await registry.fetch_quote(make_pair("USDT", "EUR"))
        assert quote.status == QuoteStatus.AVAILABLE
        assert quote.normalized_symbol == "USDT/EUR"
        assert quote.price is not None
        assert quote.price == PriceQuote.available("USDT/EUR", "0.8", "fake", "inverse").price
        assert quote.quote_context == "inverse of EUR/USDT last"

    asyncio.run(run())
