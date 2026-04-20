from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

from pricing_bot.domain.messages import BotMessage, InboundMessage
from pricing_bot.domain.pairs import PricePair, default_pairs
from pricing_bot.domain.quotes import PriceQuote


class SQLiteRepository:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    async def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.executescript(SCHEMA)
        for pair in default_pairs():
            await self.add_watched_pair(pair)

    async def save_message(self, message: InboundMessage, detected_intent: str) -> bool:
        with self._connect() as con:
            cur = con.execute(
                "INSERT OR IGNORE INTO messages VALUES (?, ?, ?, ?, ?)",
                (
                    message.correlation_id,
                    str(message.platform),
                    message.platform_message_id,
                    message.text,
                    detected_intent,
                ),
            )
            return cur.rowcount > 0

    async def save_pair(self, pair: PricePair) -> None:
        with self._connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO price_pairs VALUES (?, ?, ?, ?, ?)",
                (
                    pair.normalized_symbol,
                    pair.base_symbol,
                    pair.quote_symbol,
                    int(pair.is_default),
                    int(pair.enabled),
                ),
            )

    async def save_quote(self, quote: PriceQuote) -> None:
        with self._connect() as con:
            con.execute(
                """
                INSERT INTO quotes(normalized_symbol, status, provider_name, price, quote_context, reason)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                _quote_values(quote),
            )

    async def save_response(self, response: BotMessage) -> None:
        with self._connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO responses VALUES (?, ?, ?)",
                (response.correlation_id, response.response_type, response.text),
            )

    async def get_response(self, correlation_id: str) -> BotMessage | None:
        with self._connect() as con:
            row = con.execute(
                "SELECT response_type, text FROM responses WHERE correlation_id = ?",
                (correlation_id,),
            ).fetchone()
        if row is None:
            return None
        return BotMessage(row["response_type"], row["text"], correlation_id)

    async def add_watched_pair(self, pair: PricePair) -> None:
        with self._connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO watched_pairs VALUES (?, ?, ?, ?)",
                (pair.normalized_symbol, pair.base_symbol, pair.quote_symbol, int(pair.enabled)),
            )

    async def remove_watched_pair(self, pair: PricePair) -> bool:
        with self._connect() as con:
            cur = con.execute(
                "DELETE FROM watched_pairs WHERE normalized_symbol = ?",
                (pair.normalized_symbol,),
            )
            return cur.rowcount > 0

    async def list_watched_pairs(self) -> list[PricePair]:
        with self._connect() as con:
            rows = con.execute(
                "SELECT base_symbol, quote_symbol, enabled FROM watched_pairs ORDER BY normalized_symbol"
            ).fetchall()
        return [
            PricePair(row["base_symbol"], row["quote_symbol"], enabled=bool(row["enabled"]))
            for row in rows
        ]

    async def save_hourly_snapshot(self, quote: PriceQuote, observed_at: datetime) -> None:
        with self._connect() as con:
            con.execute(
                """
                INSERT INTO hourly_snapshots(
                    normalized_symbol, status, price, provider_name, quote_context, reason, observed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    quote.normalized_symbol,
                    quote.status.value,
                    str(quote.price) if quote.price is not None else None,
                    quote.provider_name,
                    quote.quote_context,
                    quote.reason,
                    observed_at.isoformat(),
                ),
            )

    async def recent_snapshots(self, since: datetime) -> list[sqlite3.Row]:
        with self._connect() as con:
            return con.execute(
                """
                SELECT normalized_symbol, status, price, provider_name, quote_context, reason, observed_at
                FROM hourly_snapshots
                WHERE observed_at >= ?
                ORDER BY normalized_symbol, observed_at
                """,
                (since.isoformat(),),
            ).fetchall()

    async def set_report_settings(
        self,
        channel_id: str,
        platform: str,
        report_time: str,
        timezone: str,
        enabled: bool = True,
    ) -> None:
        with self._connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO report_settings VALUES (?, ?, ?, ?, ?)",
                (channel_id, platform, report_time, timezone, int(enabled)),
            )

    async def report_settings(self) -> list[sqlite3.Row]:
        with self._connect() as con:
            return con.execute(
                """
                SELECT platform_channel_id, platform, report_time, timezone, enabled
                FROM report_settings
                WHERE enabled = 1
                """
            ).fetchall()

    def _connect(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        return con


def _quote_values(quote: PriceQuote) -> tuple[str, str, str, str | None, str | None, str | None]:
    return (
        quote.normalized_symbol,
        quote.status.value,
        quote.provider_name,
        str(quote.price) if quote.price is not None else None,
        quote.quote_context,
        quote.reason,
    )


SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    correlation_id TEXT PRIMARY KEY,
    platform TEXT NOT NULL,
    platform_message_id TEXT NOT NULL,
    text TEXT NOT NULL,
    detected_intent TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS price_pairs (
    normalized_symbol TEXT PRIMARY KEY,
    base_symbol TEXT NOT NULL,
    quote_symbol TEXT NOT NULL,
    is_default INTEGER NOT NULL,
    enabled INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS quotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    normalized_symbol TEXT NOT NULL,
    status TEXT NOT NULL,
    provider_name TEXT NOT NULL,
    price TEXT,
    quote_context TEXT,
    reason TEXT
);
CREATE TABLE IF NOT EXISTS responses (
    correlation_id TEXT PRIMARY KEY,
    response_type TEXT NOT NULL,
    text TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS watched_pairs (
    normalized_symbol TEXT PRIMARY KEY,
    base_symbol TEXT NOT NULL,
    quote_symbol TEXT NOT NULL,
    enabled INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS hourly_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    normalized_symbol TEXT NOT NULL,
    status TEXT NOT NULL,
    price TEXT,
    provider_name TEXT NOT NULL,
    quote_context TEXT,
    reason TEXT,
    observed_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS report_settings (
    platform_channel_id TEXT PRIMARY KEY,
    platform TEXT NOT NULL,
    report_time TEXT NOT NULL,
    timezone TEXT NOT NULL,
    enabled INTEGER NOT NULL
);
"""
