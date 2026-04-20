from __future__ import annotations

import asyncio

from pricing_bot.application.conversation_service import ConversationService
from pricing_bot.application.intent_service import IntentService
from pricing_bot.application.price_service import PriceService
from pricing_bot.application.response_service import ResponseService
from pricing_bot.application.watchlist_service import WatchlistService
from pricing_bot.domain.messages import InboundMessage
from pricing_bot.domain.quotes import PriceQuote
from pricing_bot.providers.base import StaticPriceProvider
from pricing_bot.providers.registry import ProviderRegistry


def make_service(repository) -> ConversationService:
    registry = ProviderRegistry(
        [StaticPriceProvider({"SOL/USDT": PriceQuote.available("SOL/USDT", "150", "fake", "last")})]
    )
    price_service = PriceService(registry, repository)
    return ConversationService(
        IntentService(),
        price_service,
        ResponseService(),
        repository,
        watchlist_service=WatchlistService(repository, price_service),
    )


def test_watch_add_remove_and_list(repository) -> None:
    async def run() -> None:
        service = make_service(repository)
        add = await service.handle(InboundMessage.dev("/watch add sol/usdt", "watch-add"))
        assert "Added SOL/USDT" in add.text
        listed = await service.handle(InboundMessage.dev("/watch list", "watch-list"))
        assert "SOL/USDT" in listed.text
        remove = await service.handle(InboundMessage.dev("/watch remove sol/usdt", "watch-remove"))
        assert "Removed SOL/USDT" in remove.text

    asyncio.run(run())


def test_report_configuration_and_now(repository) -> None:
    async def run() -> None:
        service = make_service(repository)
        here = await service.handle(InboundMessage.dev("/report here", "report-here"))
        assert "07:00 Europe/Rome" in here.text
        time = await service.handle(InboundMessage.dev("/report time 08:30 Europe/Rome", "report-time"))
        assert "08:30 Europe/Rome" in time.text
        now = await service.handle(InboundMessage.dev("/report now", "report-now"))
        assert "Daily watched-pair report" in now.text

    asyncio.run(run())
