from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace

from pricing_bot.config import Settings
from pricing_bot.llm.openai_compatible import OpenAICompatibleChatClient
from pricing_bot.llm.prompts import GENERAL_FALLBACK


def test_openai_compatible_module_exists() -> None:
    path = Path("src/pricing_bot/llm/openai_compatible.py")
    assert path.exists()
    assert "OpenAICompatibleChatClient" in path.read_text()


class FakeCompletions:
    def __init__(self) -> None:
        self.kwargs: dict[str, object] | None = None

    async def create(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="hello from api"))]
        )


def test_reply_uses_chat_completions_create() -> None:
    async def run() -> None:
        completions = FakeCompletions()
        client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
        settings = Settings(
            telegram_bot_token="t",
            discord_bot_token="d",
            openai_api_key="k",
            openai_model="test-model",
        ).validate()
        chat = OpenAICompatibleChatClient(settings, client=client)
        reply = await chat.reply("hello")
        assert reply == "hello from api"
        assert completions.kwargs is not None
        assert completions.kwargs["model"] == "test-model"
        assert completions.kwargs["messages"] == [
            {
                "role": "system",
                "content": "You are a helpful chat bot for market price conversations.\n"
                "Never invent prices. If a user asks for a market price, route the request to\n"
                "the price lookup tool or tell the application that a pair lookup is needed.\n"
                "Keep regular chat concise and do not provide financial advice.",
            },
            {"role": "user", "content": "hello"},
        ]

    asyncio.run(run())


def test_reply_falls_back_when_provider_returns_404_body() -> None:
    async def run() -> None:
        completions = FakeCompletions()
        client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
        settings = Settings(
            telegram_bot_token="t",
            discord_bot_token="d",
            openai_api_key="k",
            openai_model="test-model",
        ).validate()
        chat = OpenAICompatibleChatClient(settings, client=client)

        reply = await chat.reply("test")

        assert reply == GENERAL_FALLBACK

    class FakeCompletions:
        async def create(self, **kwargs):
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="404 page not found"))]
            )

    asyncio.run(run())


def test_reply_falls_back_when_provider_raises() -> None:
    async def run() -> None:
        completions = FakeCompletions()
        client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
        settings = Settings(
            telegram_bot_token="t",
            discord_bot_token="d",
            openai_api_key="k",
            openai_model="test-model",
        ).validate()
        chat = OpenAICompatibleChatClient(settings, client=client)

        reply = await chat.reply("test")

        assert reply == GENERAL_FALLBACK

    class FakeCompletions:
        async def create(self, **kwargs):
            raise RuntimeError("404 page not found")

    asyncio.run(run())
