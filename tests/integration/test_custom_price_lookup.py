from __future__ import annotations

import asyncio

from pricing_bot.application.conversation_service import ConversationService
from pricing_bot.application.intent_service import IntentService
from pricing_bot.application.price_service import PriceService
from pricing_bot.application.response_service import ResponseService
from pricing_bot.domain.messages import InboundMessage
from pricing_bot.domain.quotes import PriceQuote
from pricing_bot.providers.base import StaticPriceProvider
from pricing_bot.providers.registry import ProviderRegistry


def test_custom_pair_lookup(repository) -> None:
    async def run() -> None:
        registry = ProviderRegistry([StaticPriceProvider({"SOL/USDT": PriceQuote.available("SOL/USDT", "150", "fake", "last")})])
        service = ConversationService(IntentService(), PriceService(registry, repository), ResponseService(), repository)
        response = await service.handle(InboundMessage.dev("sol/usdt", "1"))
        assert response.response_type == "price"
        assert "SOL/USDT" in response.text

    asyncio.run(run())


def test_reverse_pair_lookup(repository) -> None:
    async def run() -> None:
        registry = ProviderRegistry([StaticPriceProvider({"EUR/USDT": PriceQuote.available("EUR/USDT", "1.25", "fake", "last")})])
        service = ConversationService(IntentService(), PriceService(registry, repository), ResponseService(), repository)
        response = await service.handle(InboundMessage.dev("usdt/eur", "1"))
        assert response.response_type == "price"
        assert "USDT/EUR" in response.text
        assert "0.8 EUR" in response.text
        assert "inverse of EUR/USDT" in response.text

    asyncio.run(run())
