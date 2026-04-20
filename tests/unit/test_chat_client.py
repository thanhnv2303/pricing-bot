from __future__ import annotations

import asyncio

from pricing_bot.llm.chat_client import StaticChatClient


def test_static_chat_client_returns_configured_reply() -> None:
    async def run() -> None:
        client = StaticChatClient("hello")
        assert await client.reply("anything") == "hello"

    asyncio.run(run())
