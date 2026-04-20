from __future__ import annotations

import sqlite3
from collections import defaultdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pricing_bot.application.price_service import PriceService
from pricing_bot.domain.pairs import PricePair, parse_pair
from pricing_bot.domain.quotes import QuoteStatus
from pricing_bot.storage.repositories import SQLiteRepository

DEFAULT_REPORT_TIME = "07:00"
DEFAULT_REPORT_TZ = "Europe/Rome"


class WatchlistService:
    def __init__(self, repository: SQLiteRepository, price_service: PriceService) -> None:
        self.repository = repository
        self.price_service = price_service

    async def add_pair(self, raw: str) -> PricePair | None:
        pair = parse_pair(raw)
        if pair is None:
            return None
        await self.repository.add_watched_pair(pair)
        return pair

    async def remove_pair(self, raw: str) -> PricePair | None:
        pair = parse_pair(raw)
        if pair is None:
            return None
        return pair if await self.repository.remove_watched_pair(pair) else None

    async def list_pairs(self) -> list[PricePair]:
        return await self.repository.list_watched_pairs()

    async def configure_report(self, channel_id: str, platform: str, time_text: str, tz: str) -> None:
        parse_report_time(time_text)
        parse_timezone(tz)
        await self.repository.set_report_settings(channel_id, platform, time_text, tz)

    async def capture_hourly_snapshots(self, now: datetime | None = None) -> int:
        observed_at = now or datetime.now(ZoneInfo("UTC"))
        count = 0
        for pair in await self.repository.list_watched_pairs():
            quote = await self.price_service.lookup(pair)
            await self.repository.save_hourly_snapshot(quote, observed_at)
            count += 1
        return count

    async def daily_report(self, now: datetime | None = None) -> str:
        current = now or datetime.now(ZoneInfo(DEFAULT_REPORT_TZ))
        since = current - timedelta(hours=24)
        rows = await self.repository.recent_snapshots(since)
        if not rows:
            return "Daily watched-pair report: no hourly snapshots have been collected yet."
        grouped: dict[str, list[sqlite3.Row]] = defaultdict(list)
        for row in rows:
            grouped[row["normalized_symbol"]].append(row)
        lines = [f"Daily watched-pair report ({current:%Y-%m-%d})"]
        for symbol, symbol_rows in sorted(grouped.items()):
            latest = symbol_rows[-1]
            price = latest["price"]
            if latest["status"] == QuoteStatus.AVAILABLE.value and price is not None:
                lines.append(f"- {symbol}: latest {price} via {latest['provider_name']}")
            else:
                lines.append(f"- {symbol}: unavailable ({latest['reason'] or 'no reason provided'})")
        return "\n".join(lines)


def parse_report_time(value: str) -> tuple[int, int]:
    parts = value.strip().split(":")
    if len(parts) != 2:
        raise ValueError("Report time must use HH:MM")
    hour, minute = int(parts[0]), int(parts[1])
    if hour not in range(24) or minute not in range(60):
        raise ValueError("Report time must be a valid 24-hour HH:MM value")
    return hour, minute


def parse_timezone(value: str) -> ZoneInfo:
    try:
        return ZoneInfo(value)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(f"Unknown timezone: {value}") from exc
