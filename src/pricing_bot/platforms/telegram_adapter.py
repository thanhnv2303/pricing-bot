from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from pricing_bot.application.conversation_service import ConversationService
from pricing_bot.application.watchlist_service import WatchlistService
from pricing_bot.config import Settings
from pricing_bot.domain.messages import InboundMessage
from pricing_bot.platforms.base import PlatformAdapter, build_message


class TelegramAdapter(PlatformAdapter):
    def __init__(self, settings: Settings, conversation_service: ConversationService) -> None:
        super().__init__(conversation_service)
        self.settings = settings

    @staticmethod
    def normalize_update(update: Any) -> InboundMessage:
        message = update.message or update.channel_post
        user = message.from_user or getattr(message, "sender_chat", None)
        display_name = getattr(user, "full_name", None) or getattr(user, "title", None) or "Telegram Channel"
        return build_message(
            "telegram",
            message.message_id,
            getattr(user, "id", message.chat_id),
            message.chat_id,
            message.text or "",
            display_name,
            getattr(message.chat, "type", "unknown"),
        )

    async def start(self) -> None:
        try:
            from telegram.ext import ApplicationBuilder, MessageHandler, filters
        except ImportError as exc:
            raise RuntimeError("python-telegram-bot is required for Telegram") from exc
        token = self.settings.telegram_bot_token
        if token is None:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is required for Telegram")

        async def on_message(update: Any, context: Any) -> None:
            inbound = self.normalize_update(update)
            if not inbound.text.strip():
                return
            response = await self.conversation_service.handle(inbound)
            await context.bot.send_message(chat_id=inbound.platform_channel_id, text=response.text)

        app = ApplicationBuilder().token(token).build()
        app.add_handler(MessageHandler(filters.TEXT, on_message))
        app.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST & filters.TEXT, on_message))
        await app.initialize()
        await app.start()
        if app.updater is None:
            raise RuntimeError("Telegram polling updater is unavailable")
        await app.updater.start_polling()
        background_tasks = self._start_background_tasks(app.bot)
        try:
            await asyncio.Event().wait()
        finally:
            for task in background_tasks:
                task.cancel()
            await app.updater.stop()
            await app.stop()
            await app.shutdown()

    def _watchlist_service(self) -> WatchlistService | None:
        return self.conversation_service.watchlist_service

    def _start_background_tasks(self, bot: Any) -> list[asyncio.Task[None]]:
        service = self._watchlist_service()
        if service is None:
            return []
        return [
            asyncio.create_task(self._hourly_snapshot_loop(service)),
            asyncio.create_task(self._daily_report_loop(service, bot)),
        ]

    async def _hourly_snapshot_loop(self, service: WatchlistService) -> None:
        while True:
            await service.capture_hourly_snapshots()
            await asyncio.sleep(3600)

    async def _daily_report_loop(self, service: WatchlistService, bot: Any) -> None:
        sent_keys: set[str] = set()
        while True:
            for setting in await service.repository.report_settings():
                tz = ZoneInfo(setting["timezone"])
                now = datetime.now(tz)
                key = f"{setting['platform_channel_id']}:{now:%Y-%m-%d}:{setting['report_time']}"
                if now.strftime("%H:%M") == setting["report_time"] and key not in sent_keys:
                    await bot.send_message(
                        chat_id=setting["platform_channel_id"],
                        text=await service.daily_report(now),
                    )
                    sent_keys.add(key)
            await asyncio.sleep(60)
