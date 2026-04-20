from __future__ import annotations

import argparse
import asyncio
import hashlib

from pricing_bot.application.conversation_service import ConversationService
from pricing_bot.application.intent_service import IntentService
from pricing_bot.application.price_service import PriceService
from pricing_bot.application.response_service import ResponseService
from pricing_bot.application.watchlist_service import WatchlistService
from pricing_bot.config import Settings
from pricing_bot.domain.messages import InboundMessage
from pricing_bot.domain.quotes import PriceQuote
from pricing_bot.llm.chat_client import StaticChatClient
from pricing_bot.llm.openai_compatible import OpenAICompatibleChatClient
from pricing_bot.platforms.base import PlatformAdapter
from pricing_bot.platforms.discord_adapter import DiscordAdapter
from pricing_bot.platforms.telegram_adapter import TelegramAdapter
from pricing_bot.providers.base import StaticPriceProvider
from pricing_bot.providers.ccxt_crypto import CcxtCryptoProvider
from pricing_bot.providers.exchangerate_fiat import ExchangeRateFiatProvider
from pricing_bot.providers.registry import ProviderRegistry
from pricing_bot.storage.database import sqlite_path_from_url
from pricing_bot.storage.repositories import SQLiteRepository


async def build_demo_conversation(settings: Settings) -> ConversationService:
    repo = SQLiteRepository(sqlite_path_from_url(settings.database_url))
    await repo.initialize()
    demo_quotes = {
        "ETH/USDT": PriceQuote.available("ETH/USDT", "3250.10", "demo", "demo quote"),
        "BNB/USDT": PriceQuote.available("BNB/USDT", "590.20", "demo", "demo quote"),
        "USD/VND": PriceQuote.available("USD/VND", "25300", "demo", "demo quote"),
        "EUR/VND": PriceQuote.available("EUR/VND", "27300", "demo", "demo quote"),
    }
    registry = ProviderRegistry([StaticPriceProvider(demo_quotes, "demo")], settings.price_cache_ttl_seconds)
    price_service = PriceService(registry, repo)
    watchlist_service = WatchlistService(repo, price_service)
    return ConversationService(
        IntentService(),
        price_service,
        ResponseService(),
        repo,
        StaticChatClient(),
        watchlist_service,
    )


async def build_live_conversation(settings: Settings) -> ConversationService:
    repo = SQLiteRepository(sqlite_path_from_url(settings.database_url))
    await repo.initialize()
    providers = [
        CcxtCryptoProvider(settings.default_crypto_exchanges),
        ExchangeRateFiatProvider(settings.fiat_provider_base_url, settings.fiat_provider_api_key),
    ]
    registry = ProviderRegistry(providers, settings.price_cache_ttl_seconds)
    price_service = PriceService(registry, repo)
    watchlist_service = WatchlistService(repo, price_service)
    return ConversationService(
        IntentService(),
        price_service,
        ResponseService(),
        repo,
        OpenAICompatibleChatClient(settings),
        watchlist_service,
    )


async def run_dev_message(text: str) -> str:
    settings = Settings(
        telegram_bot_token="disabled",
        discord_bot_token="disabled",
        openai_api_key="demo",
        openai_model="demo",
        database_url="sqlite:///./data/pricing_bot.db",
    ).validate()
    service = await build_demo_conversation(settings)
    message_id = "dev-" + hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]
    response = await service.handle(InboundMessage.dev(text, message_id))
    return response.text


async def run_enabled_adapters(settings: Settings, service: ConversationService) -> None:
    adapters: list[PlatformAdapter] = []
    if settings.enable_telegram:
        adapters.append(TelegramAdapter(settings, service))
    if settings.enable_discord:
        adapters.append(DiscordAdapter(settings, service))
    if not adapters:
        raise RuntimeError("No adapters enabled")
    await asyncio.gather(*(adapter.start() for adapter in adapters))


async def async_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--message", help="Run one local development message and print the bot response")
    args = parser.parse_args(argv)
    if args.message:
        print(await run_dev_message(args.message))
        return 0
    settings = Settings.from_env()
    service = await build_live_conversation(settings)
    print("Pricing bot is running. Press Ctrl+C to stop.")
    await run_enabled_adapters(settings, service)
    return 0


def main() -> None:
    raise SystemExit(asyncio.run(async_main()))


if __name__ == "__main__":
    main()
