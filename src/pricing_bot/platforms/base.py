from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone

from pricing_bot.application.conversation_service import ConversationService
from pricing_bot.domain.messages import BotMessage, InboundMessage


class PlatformAdapter(ABC):
    def __init__(self, conversation_service: ConversationService) -> None:
        self.conversation_service = conversation_service

    @abstractmethod
    async def start(self) -> None:
        raise NotImplementedError

    async def handle_normalized(self, message: InboundMessage) -> BotMessage:
        return await self.conversation_service.handle(message)


def build_message(
    platform: str,
    message_id: str,
    user_id: str,
    channel_id: str,
    text: str,
    display_name: str = "Unknown",
    channel_type: str = "unknown",
) -> InboundMessage:
    return InboundMessage(
        platform=platform,
        platform_message_id=str(message_id),
        platform_user_id=str(user_id),
        platform_channel_id=str(channel_id),
        channel_type=channel_type,
        display_name=display_name,
        text=text,
        received_at=datetime.now(timezone.utc),
    )
