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


def test_default_price_lookup_returns_price(repository) -> None:
    async def run() -> None:
        registry = ProviderRegistry([StaticPriceProvider({"USD/VND": PriceQuote.available("USD/VND", "25300", "fake", "reference")})])
        service = ConversationService(IntentService(), PriceService(registry, repository), ResponseService(), repository)
        response = await service.handle(InboundMessage.dev("usd/vnd", "1"))
        assert response.response_type == "price"
        assert "USD/VND" in response.text

    asyncio.run(run())


def test_duplicate_request_returns_same_response(repository) -> None:
    async def run() -> None:
        registry = ProviderRegistry([StaticPriceProvider({"USD/VND": PriceQuote.available("USD/VND", "25300", "fake", "reference")})])
        service = ConversationService(IntentService(), PriceService(registry, repository), ResponseService(), repository)
        message = InboundMessage.dev("usd/vnd", "same")
        first = await service.handle(message)
        second = await service.handle(message)
        assert first.text == second.text

    asyncio.run(run())
