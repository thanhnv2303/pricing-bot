from __future__ import annotations

import asyncio

from pricing_bot.application.conversation_service import ConversationService
from pricing_bot.application.intent_service import IntentService
from pricing_bot.application.price_service import PriceService
from pricing_bot.application.response_service import ResponseService
from pricing_bot.domain.messages import InboundMessage
from pricing_bot.llm.chat_client import StaticChatClient
from pricing_bot.providers.registry import ProviderRegistry


def test_help_command_returns_available_commands_without_llm() -> None:
    async def run() -> None:
        service = ConversationService(
            IntentService(),
            PriceService(ProviderRegistry([])),
            ResponseService(),
            chat_client=StaticChatClient("llm response"),
        )
        response = await service.handle(InboundMessage.dev("/help"))
        assert response.response_type == "help"
        assert "/price <pair>" in response.text
        assert "Normal chat" in response.text
        assert response.text != "llm response"

    asyncio.run(run())


def test_commands_alias_returns_help() -> None:
    async def run() -> None:
        service = ConversationService(IntentService(), PriceService(ProviderRegistry([])), ResponseService())
        response = await service.handle(InboundMessage.dev("/commands"))
        assert response.response_type == "help"

    asyncio.run(run())
