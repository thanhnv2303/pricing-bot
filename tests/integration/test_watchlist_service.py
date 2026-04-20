from __future__ import annotations

import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

from pricing_bot.application.price_service import PriceService
from pricing_bot.application.watchlist_service import WatchlistService
from pricing_bot.domain.quotes import PriceQuote
from pricing_bot.providers.base import StaticPriceProvider
from pricing_bot.providers.registry import ProviderRegistry


def test_hourly_snapshot_and_daily_report(repository) -> None:
    async def run() -> None:
        registry = ProviderRegistry(
            [StaticPriceProvider({"ETH/USDT": PriceQuote.available("ETH/USDT", "3000", "fake", "last")})]
        )
        service = WatchlistService(repository, PriceService(registry, repository))
        await service.add_pair("eth/usdt")
        count = await service.capture_hourly_snapshots(datetime(2026, 4, 20, 6, 0, tzinfo=ZoneInfo("UTC")))
        report = await service.daily_report(datetime(2026, 4, 20, 7, 0, tzinfo=ZoneInfo("Europe/Rome")))
        assert count >= 1
        assert "ETH/USDT" in report
        assert "3000" in report

    asyncio.run(run())
