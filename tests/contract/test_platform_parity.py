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


def test_platforms_get_equivalent_price_behavior() -> None:
    async def run() -> None:
        registry = ProviderRegistry([StaticPriceProvider({"ETH/USDT": PriceQuote.available("ETH/USDT", "1", "fake", "last")})])
        service = ConversationService(IntentService(), PriceService(registry), ResponseService())
        telegram = await service.handle(InboundMessage.dev("eth usdt", "telegram-1"))
        discord = await service.handle(InboundMessage.dev("eth usdt", "discord-1"))
        assert telegram.response_type == discord.response_type == "price"
        assert "ETH/USDT" in telegram.text
        assert "ETH/USDT" in discord.text

    asyncio.run(run())
