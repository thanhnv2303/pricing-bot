from __future__ import annotations

import asyncio

from pricing_bot.application.conversation_service import ConversationService
from pricing_bot.application.intent_service import IntentService
from pricing_bot.application.price_service import PriceService
from pricing_bot.application.response_service import ResponseService
from pricing_bot.domain.messages import InboundMessage
from pricing_bot.llm.chat_client import StaticChatClient
from pricing_bot.providers.registry import ProviderRegistry


def test_general_chat_response() -> None:
    async def run() -> None:
        service = ConversationService(
            IntentService(),
            PriceService(ProviderRegistry([])),
            ResponseService(),
            chat_client=StaticChatClient("hello human"),
        )
        response = await service.handle(InboundMessage.dev("hello bot"))
        assert response.response_type == "general_chat"
        assert response.text == "hello human"

    asyncio.run(run())
