from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum


class Platform(str, Enum):
    TELEGRAM = "telegram"
    DISCORD = "discord"
    DEV = "dev"


class MessageDirection(str, Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"


@dataclass(frozen=True, slots=True)
class InboundMessage:
    platform: Platform | str
    platform_message_id: str
    platform_user_id: str
    platform_channel_id: str
    channel_type: str
    display_name: str
    text: str
    received_at: datetime

    @property
    def correlation_id(self) -> str:
        return f"{self.platform}:{self.platform_message_id}"

    @classmethod
    def dev(cls, text: str, message_id: str = "dev-1") -> InboundMessage:
        return cls("dev", message_id, "dev-user", "dev-channel", "cli", "Developer", text, datetime.now(timezone.utc))


@dataclass(frozen=True, slots=True)
class BotMessage:
    response_type: str
    text: str
    correlation_id: str
    reply_to_platform_message_id: str | None = None
