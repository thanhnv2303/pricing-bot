from __future__ import annotations

from typing import Any

from pricing_bot.application.conversation_service import ConversationService
from pricing_bot.config import Settings
from pricing_bot.domain.messages import InboundMessage
from pricing_bot.platforms.base import PlatformAdapter, build_message


class DiscordAdapter(PlatformAdapter):
    def __init__(self, settings: Settings, conversation_service: ConversationService) -> None:
        super().__init__(conversation_service)
        self.settings = settings

    @staticmethod
    def normalize_message(message: Any) -> InboundMessage:
        return build_message(
            "discord",
            message.id,
            message.author.id,
            message.channel.id,
            message.content,
            getattr(message.author, "display_name", str(message.author)),
            "guild" if getattr(message, "guild", None) else "direct",
        )

    async def start(self) -> None:
        try:
            import discord
        except ImportError as exc:
            raise RuntimeError("discord.py is required for Discord") from exc

        adapter = self
        intents = discord.Intents.default()
        intents.message_content = True
        token = self.settings.discord_bot_token
        if token is None:
            raise RuntimeError("DISCORD_BOT_TOKEN is required for Discord")

        class Client(discord.Client):
            async def on_message(self, message: Any) -> None:
                if message.author == self.user:
                    return
                inbound = adapter.normalize_message(message)
                response = await adapter.conversation_service.handle(inbound)
                await message.channel.send(response.text)

        client = Client(intents=intents)
        await client.start(token)
